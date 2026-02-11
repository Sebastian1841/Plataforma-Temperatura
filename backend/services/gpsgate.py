import os
import time
import re
import requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.datetime_utils import utc_to_chile

BASE_URL = "https://www.sinergygroupchile.cl/comGpsGate/api/v.1"


class GpsGateService:
    """
    Servicio configurable por:
    - application_id
    - group_id
    - env var del token

    ✅ Multi-temperaturas dinámicas:
    - Devuelve temperatura_1 / temperatura_2 (compat)
    - Devuelve también `temperaturas` (dict)
    - APLANA keys dinámicas al root del row (para tabla Vue dinámica)
    - Expone métodos para dropdown:
        * get_temperature_keys()
        * get_temperature_keys_for_range()
        * get_temperature_keys_from_rows()
        * get_temperature_keys_from_last_tracks()

    ✅ IMPORTANTE:
    - NO limitamos cantidad de variables.
    - Las variables que aparezcan se normalizan a temperatura_N.
    """

    def __init__(
        self,
        application_id: int = None,
        group_id: int = None,
        token_env: str = "GPSGATE_TOKEN",
        patentes_ttl: int = 300,
        temps_ttl: int = 20,
        temp_keys_ttl: int = 120,
        temp_keys_sample_size: int = 12,
        temp_keys_range_ttl: int = 60,  # cache por rango (rápido)
    ):
        # =========================
        # ✅ TOKEN
        # =========================
        token = os.getenv(token_env)
        if not token:
            raise RuntimeError(f"{token_env} no configurado")

        # =========================
        # ✅ APP / GROUP por ENV si no vienen
        # =========================
        if application_id is None:
            env_app = os.getenv("GPSGATE_APP_ID")
            if not env_app:
                raise RuntimeError(
                    "GPSGATE_APP_ID no configurado en .env (o pasa application_id al constructor)"
                )
            application_id = int(env_app)

        if group_id is None:
            env_group = os.getenv("GPSGATE_GROUP_ID")
            if not env_group:
                raise RuntimeError(
                    "GPSGATE_GROUP_ID no configurado en .env (o pasa group_id al constructor)"
                )
            group_id = int(env_group)

        self.application_id = int(application_id)
        self.group_id = int(group_id)

        self._PATENTES_TTL = patentes_ttl
        self._TEMPS_TTL = temps_ttl

        # cache por instancia (así no se mezclan apps/grupos)
        self._PATENTES_CACHE = {"data": None, "timestamp": 0}
        self._TEMPS_CACHE = {"data": None, "timestamp": 0}

        # cache keys (dropdown)
        self._TEMP_KEYS_TTL = temp_keys_ttl
        self._TEMP_KEYS_SAMPLE_SIZE = temp_keys_sample_size
        self._TEMP_KEYS_CACHE = {"data": None, "timestamp": 0}

        # cache keys por rango: (user_id, from, to) -> {data, timestamp}
        self._TEMP_KEYS_RANGE_TTL = temp_keys_range_ttl
        self._TEMP_KEYS_RANGE_CACHE = {}

        self.session = requests.Session()
        self.session.headers.update({"Authorization": token})

    # =========================
    # REQUEST BASE
    # =========================
    def _get(self, url: str):
        r = self.session.get(url, timeout=20)
        r.raise_for_status()
        return r.json()

    # =========================
    # PATENTES / USUARIOS DEL GRUPO
    # =========================
    def get_patentes(self):
        now = time.time()
        if (
            self._PATENTES_CACHE["data"] is not None
            and now - self._PATENTES_CACHE["timestamp"] < self._PATENTES_TTL
        ):
            return self._PATENTES_CACHE["data"]

        groups = self._get(f"{BASE_URL}/applications/{self.application_id}/groups")

        group = next((g for g in groups if g.get("id") == self.group_id), None)
        if not group:
            raise RuntimeError(
                f"Grupo {self.group_id} no encontrado en app {self.application_id}"
            )

        user_ids = group.get("usersIds") or []
        if not user_ids:
            self._PATENTES_CACHE["data"] = []
            self._PATENTES_CACHE["timestamp"] = now
            return []

        def fetch_user(user_id: int):
            try:
                user = self._get(
                    f"{BASE_URL}/applications/{self.application_id}/users/{user_id}"
                )
                nombre = user.get("surname") or user.get("name") or f"ID {user_id}"
                return {"user_id": user_id, "surname": nombre}
            except Exception:
                return None

        patentes = []
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(fetch_user, uid) for uid in user_ids]
            for f in as_completed(futures):
                r = f.result()
                if r:
                    patentes.append(r)

        patentes.sort(key=lambda x: (x.get("surname") or "").lower())

        self._PATENTES_CACHE["data"] = patentes
        self._PATENTES_CACHE["timestamp"] = now
        return patentes

    # =========================
    # TIME PARSE
    # =========================
    def _parse_time(self, utc_str: str):
        try:
            return datetime.fromisoformat(utc_str.replace("Z", "+00:00")).timestamp()
        except Exception:
            return utc_str

    # =========================
    # DETECCIÓN: KEYS DE TEMPERATURAS (RAW)
    # =========================
    def _looks_like_temperature_key(self, key: str) -> bool:
        if not key:
            return False
        k = key.lower().strip()
        if "template" in k:
            return False
        return (
            "temperatura" in k
            or "dallastemperature" in k
            or k.startswith("temp")
            or " temp" in k
        )

    def _extract_index_from_key(self, key: str):
        """
        Extrae el número del sensor desde la key:
        temperatura1, temperatura_2, temp3, dallasTemperature4, etc.
        """
        if not key:
            return None
        m = re.search(r"(\d+)", key)
        if not m:
            return None
        try:
            return int(m.group(1))
        except Exception:
            return None

    def _normalize_temp_key(self, raw_key: str, used_indexes: set):
        """
        Normaliza cualquier raw_key de temperatura a: temperatura_N

        ✅ Mejora:
        - Si trae número y está libre => usa ese
        - Si trae número pero ya está ocupado => busca el siguiente libre
        - Si NO trae número => busca el siguiente libre desde 1
        """
        idx = self._extract_index_from_key(raw_key)

        if idx is None:
            idx = 1
            while idx in used_indexes:
                idx += 1
            used_indexes.add(idx)
            return f"temperatura_{idx}"

        # trae idx, pero puede estar ocupado
        if idx in used_indexes:
            nxt = 1
            while nxt in used_indexes:
                nxt += 1
            used_indexes.add(nxt)
            return f"temperatura_{nxt}"

        used_indexes.add(idx)
        return f"temperatura_{idx}"

    # =========================
    # DROPDOWN: KEYS DESDE ROWS
    # =========================
    def get_temperature_keys_from_rows(self, rows):
        """
        Lee keys aplanadas de rows y devuelve solo temperatura_*
        ✅ SIN LIMITE
        """
        keys = set()
        for r in rows or []:
            if not isinstance(r, dict):
                continue
            for k in r.keys():
                if isinstance(k, str) and k.startswith("temperatura_"):
                    keys.add(k)

        def key_sort(x):
            try:
                return int(x.split("_")[1])
            except Exception:
                return 999999

        return sorted(keys, key=key_sort)

    # =========================
    # DROPDOWN: KEYS DESDE ÚLTIMOS TRACKS (SAMPLE)
    # =========================
    def get_temperature_keys_from_last_tracks(self):
        """
        Detecta variables de temperatura mirando el último track de un sample de patentes.
        Devuelve keys NORMALIZADAS: temperatura_1, temperatura_2, ...
        ✅ SIN LIMITE
        """
        now = time.time()
        if (
            self._TEMP_KEYS_CACHE["data"] is not None
            and now - self._TEMP_KEYS_CACHE["timestamp"] < self._TEMP_KEYS_TTL
        ):
            return self._TEMP_KEYS_CACHE["data"]

        patentes = self.get_patentes()
        if not patentes:
            keys = ["temperatura_1"]
            self._TEMP_KEYS_CACHE.update({"data": keys, "timestamp": now})
            return keys

        sample = patentes[: max(1, min(self._TEMP_KEYS_SAMPLE_SIZE, len(patentes)))]
        found_raw = []

        def fetch_last_vars(p):
            try:
                user_id = p["user_id"]
                tracks = self._get(
                    f"{BASE_URL}/applications/{self.application_id}/users/{user_id}/tracks"
                )
                if not tracks:
                    return None
                last = tracks[-1]
                return last.get("variables", {}) or {}
            except Exception:
                return None

        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(fetch_last_vars, p) for p in sample]
            for f in as_completed(futures):
                vars_ = f.result()
                if not vars_:
                    continue
                for k in vars_.keys():
                    if self._looks_like_temperature_key(k):
                        found_raw.append(k)

        used = set()
        normalized = set()

        # compat primero
        if "temperatura1" in found_raw or "dallasTemperature1" in found_raw:
            used.add(1)
            normalized.add("temperatura_1")
        if "temperatura2" in found_raw or "dallasTemperature2" in found_raw:
            used.add(2)
            normalized.add("temperatura_2")

        for k in found_raw:
            if k in (
                "temperatura1",
                "temperatura2",
                "dallasTemperature1",
                "dallasTemperature2",
            ):
                continue
            normalized.add(self._normalize_temp_key(k, used))

        def key_sort(x):
            try:
                return int(x.split("_")[1])
            except Exception:
                return 999999

        keys = sorted(normalized, key=key_sort) if normalized else ["temperatura_1"]

        self._TEMP_KEYS_CACHE.update({"data": keys, "timestamp": now})
        return keys

    # =========================
    # DROPDOWN: KEYS POR RANGO (CONSULTA REAL)
    # =========================
    def get_temperature_keys_for_range(
        self, user_id: int, from_date: str, to_date: str
    ):
        cache_key = (int(user_id), str(from_date), str(to_date))
        now = time.time()

        cached = self._TEMP_KEYS_RANGE_CACHE.get(cache_key)
        if cached and (now - cached["timestamp"] < self._TEMP_KEYS_RANGE_TTL):
            return cached["data"]

        rows = self.get_temperaturas_rango(user_id, from_date, to_date, order="asc")
        keys = self.get_temperature_keys_from_rows(rows)

        self._TEMP_KEYS_RANGE_CACHE[cache_key] = {"data": keys, "timestamp": now}
        return keys

    # =========================
    # DROPDOWN: API SIMPLE
    # =========================
    def get_temperature_keys(self):
        return self.get_temperature_keys_from_last_tracks()

    # =========================
    # EXTRACT: MULTI TEMPS
    # =========================
    def _extract_temperatures_dict(self, variables: dict):
        """
        Retorna:
        - temps: dict dinámico NORMALIZADO (temperatura_N)
        - t1, t2: compat
        - variables_disponibles: keys con valor (no None)
        """
        variables = variables or {}
        temps = {}
        used = set()

        # compat clásica
        t1 = variables.get("temperatura1")
        if t1 is None:
            t1 = variables.get("dallasTemperature1")

        t2 = variables.get("temperatura2")
        if t2 is None:
            t2 = variables.get("dallasTemperature2")

        temps["temperatura_1"] = t1
        temps["temperatura_2"] = t2
        used.update({1, 2})

        # dinámicas sin límite
        for k, v in variables.items():
            if not self._looks_like_temperature_key(k):
                continue
            if k in (
                "temperatura1",
                "temperatura2",
                "dallasTemperature1",
                "dallasTemperature2",
            ):
                continue

            norm = self._normalize_temp_key(k, used)
            if norm not in temps:
                temps[norm] = v

        variables_disponibles = [k for k, v in temps.items() if v is not None]
        if not variables_disponibles:
            variables_disponibles = ["temperatura_1"]

        return temps, t1, t2, variables_disponibles

    def _flatten_temperatures_to_row(self, row: dict, temps: dict):
        # aplanar todas las temperaturas dinámicas al root
        for k, v in (temps or {}).items():
            if isinstance(k, str) and k.startswith("temperatura_"):
                row[k] = v

    # =========================
    # (NUEVO) FILTRO DE ROWS POR KEYS
    # Útil para reportes: mostrar solo variables seleccionadas
    # =========================
    def filter_rows_by_keys(self, rows, keys):
        """
        Deja en cada row solo las keys temperatura_* indicadas en `keys`.
        - Mantiene siempre: fecha_hora, variables_disponibles, temperaturas (filtrado) si existe
        """
        if not keys:
            return rows

        allowed = set(keys)
        out = []
        for r in rows or []:
            if not isinstance(r, dict):
                continue

            nr = dict(r)

            # limpiar temperatura_* que no estén en allowed
            for k in list(nr.keys()):
                if (
                    isinstance(k, str)
                    and k.startswith("temperatura_")
                    and k not in allowed
                ):
                    nr.pop(k, None)

            # filtrar dict temperaturas si existe
            temps = nr.get("temperaturas")
            if isinstance(temps, dict):
                nr["temperaturas"] = {k: v for k, v in temps.items() if k in allowed}

            # recalcular disponibles
            temps2 = nr.get("temperaturas")
            if isinstance(temps2, dict):
                nr["variables_disponibles"] = [
                    k for k, v in temps2.items() if v is not None
                ]
                if not nr["variables_disponibles"]:
                    nr["variables_disponibles"] = list(sorted(allowed))
            else:
                nr["variables_disponibles"] = list(sorted(allowed))

            out.append(nr)

        return out

    # =========================
    # TEMPERATURAS POR FECHA
    # =========================
    def get_temperaturas(self, user_id: int, date: str, order: str = "asc"):
        tracks = self._get(
            f"{BASE_URL}/applications/{self.application_id}/users/{user_id}/tracks?Date={date}"
        )

        rows = []
        for t in tracks or []:
            utc = t.get("utc")
            if not utc:
                continue

            variables = t.get("variables", {}) or {}
            temps, t1, t2, available = self._extract_temperatures_dict(variables)

            row = {
                "_sort": self._parse_time(utc),
                "fecha_hora": utc_to_chile(utc),
                # compat
                "temperatura_1": t1,
                "temperatura_2": t2,
                # dinámico
                "temperaturas": temps,
                "variables_disponibles": available,
            }

            self._flatten_temperatures_to_row(row, temps)
            rows.append(row)

        reverse = True if order.lower() == "desc" else False
        rows.sort(key=lambda r: r["_sort"], reverse=reverse)

        for r in rows:
            r.pop("_sort", None)

        return rows

    # =========================
    # TEMPERATURAS RANGO
    # =========================
    def get_temperaturas_rango(
        self, user_id: int, from_date: str, to_date: str, order: str = "asc"
    ):
        inicio = datetime.fromisoformat(from_date)
        fin = datetime.fromisoformat(to_date)

        rows = []
        fecha = inicio
        while fecha <= fin:
            date_str = fecha.strftime("%Y-%m-%d")

            tracks = self._get(
                f"{BASE_URL}/applications/{self.application_id}/users/{user_id}/tracks?Date={date_str}"
            )

            for t in tracks or []:
                utc = t.get("utc")
                if not utc:
                    continue

                variables = t.get("variables", {}) or {}
                temps, t1, t2, available = self._extract_temperatures_dict(variables)

                row = {
                    "_sort": self._parse_time(utc),
                    "fecha_hora": utc_to_chile(utc),
                    # compat
                    "temperatura_1": t1,
                    "temperatura_2": t2,
                    # dinámico
                    "temperaturas": temps,
                    "variables_disponibles": available,
                }

                self._flatten_temperatures_to_row(row, temps)
                rows.append(row)

            fecha += timedelta(days=1)

        reverse = True if order.lower() == "desc" else False
        rows.sort(key=lambda r: r["_sort"], reverse=reverse)

        for r in rows:
            r.pop("_sort", None)

        return rows

    # =========================
    # TEMPERATURAS ACTUALES
    # =========================
    def get_temperaturas_actuales(self):
        now = time.time()
        if (
            self._TEMPS_CACHE["data"] is not None
            and now - self._TEMPS_CACHE["timestamp"] < self._TEMPS_TTL
        ):
            return self._TEMPS_CACHE["data"]

        patentes = self.get_patentes()
        resultados = []

        def fetch_last(p):
            try:
                user_id = p["user_id"]
                surname = p["surname"]

                tracks = self._get(
                    f"{BASE_URL}/applications/{self.application_id}/users/{user_id}/tracks"
                )
                if not tracks:
                    return None

                last = tracks[-1]
                utc = last.get("utc")
                if not utc:
                    return None

                variables = last.get("variables", {}) or {}
                temps, t1, t2, available = self._extract_temperatures_dict(variables)

                row = {
                    "user_id": user_id,
                    "surname": surname,
                    "fecha_hora": utc_to_chile(utc),
                    # compat
                    "temperatura_1": t1,
                    "temperatura_2": t2,
                    # dinámico
                    "temperaturas": temps,
                    "variables_disponibles": available,
                }

                self._flatten_temperatures_to_row(row, temps)
                return row
            except Exception:
                return None

        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(fetch_last, p) for p in patentes]
            for f in as_completed(futures):
                r = f.result()
                if r:
                    resultados.append(r)

        self._TEMPS_CACHE["data"] = resultados
        self._TEMPS_CACHE["timestamp"] = now
        return resultados
