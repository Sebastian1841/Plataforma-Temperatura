import os
import time
import re
import requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.datetime_utils import utc_to_chile

# Base del API GPS Gate (instancia Sinergy)
BASE_URL = "https://www.sinergygroupchile.cl/comGpsGate/api/v.1"


class GpsGateService:
    """
    GpsGateService

    Cliente/adapter hacia GPS Gate (API v.1) con:
    - Configuración por env (token / app_id / group_id) o parámetros del constructor
    - Cachés in-memory por instancia (TTL) para patentes, temperaturas y keys del dropdown
    - Soporte de temperaturas dinámicas SIN LÍMITE:
        * compat: temperatura_1 / temperatura_2
        * dinámico: dict `temperaturas` + keys aplanadas en el root del row

    Objetivo funcional
    - Unificar múltiples nombres de variables que vienen desde GPS Gate
      (temperatura1, dallasTemperature1, temp3, etc.) y normalizarlas a:
          temperatura_1, temperatura_2, ..., temperatura_N
    - Permitir que el frontend (Vue) pueda:
        1) Renderizar tablas dinámicas (keys en root del row)
        2) Construir dropdowns de variables disponibles por:
            - sample de últimos tracks
            - rango real por user_id y fechas
            - keys presentes en rows ya obtenidos

    Configuración (ENV)
    - GPSGATE_TOKEN (por defecto): token Authorization
      (puedes cambiar el nombre via token_env)
    - GPSGATE_APP_ID: application id por defecto
    - GPSGATE_GROUP_ID: group id por defecto

    Nota de caché
    - Todos los caches viven en memoria (por proceso).
      Si hay múltiples workers (gunicorn), cada worker tendrá su propia caché.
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
        """
        Args:
            application_id (int|None): si None, se toma GPSGATE_APP_ID desde env.
            group_id (int|None): si None, se toma GPSGATE_GROUP_ID desde env.
            token_env (str): nombre de la env var que contiene el token.
            patentes_ttl (int): segundos de caché para patentes del grupo.
            temps_ttl (int): segundos de caché para temperaturas actuales.
            temp_keys_ttl (int): segundos de caché para keys (sample últimos tracks).
            temp_keys_sample_size (int): cuántas patentes se muestrean para detectar keys.
            temp_keys_range_ttl (int): segundos de caché para keys por rango por usuario.

        Raises:
            RuntimeError: si faltan envs necesarias (token, app_id, group_id).
        """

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

        # TTLs (segundos)
        self._PATENTES_TTL = patentes_ttl
        self._TEMPS_TTL = temps_ttl

        # cache por instancia (así no se mezclan apps/grupos si se crean varias instancias)
        self._PATENTES_CACHE = {"data": None, "timestamp": 0}
        self._TEMPS_CACHE = {"data": None, "timestamp": 0}

        # cache keys (dropdown por sample de últimos tracks)
        self._TEMP_KEYS_TTL = temp_keys_ttl
        self._TEMP_KEYS_SAMPLE_SIZE = temp_keys_sample_size
        self._TEMP_KEYS_CACHE = {"data": None, "timestamp": 0}

        # cache keys por rango: (user_id, from, to) -> {data, timestamp}
        self._TEMP_KEYS_RANGE_TTL = temp_keys_range_ttl
        self._TEMP_KEYS_RANGE_CACHE = {}

        # Session HTTP reutilizable (keep-alive)
        self.session = requests.Session()
        self.session.headers.update({"Authorization": token})

    # =========================
    # REQUEST BASE
    # =========================
    def _get(self, url: str):
        """
        GET JSON con timeout y raise_for_status.

        Args:
            url (str): URL completa.

        Returns:
            dict|list: JSON parseado.

        Raises:
            requests.HTTPError: si status code no es 2xx.
            requests.RequestException: timeout / network errors.
        """
        r = self.session.get(url, timeout=20)
        r.raise_for_status()
        return r.json()

    # =========================
    # PATENTES / USUARIOS DEL GRUPO
    # =========================
    def get_patentes(self):
        """
        Obtiene patentes (user_id + surname/name) a partir del group_id de la app.

        - Cacheado por TTL (patentes_ttl).
        - Primero obtiene groups, busca el group_id, lee usersIds.
        - Luego consulta cada user en paralelo para construir nombre/patente.

        Returns:
            list[dict]: [{ "user_id": int, "surname": str }, ...]

        Raises:
            RuntimeError: si no existe el grupo en la app.
        """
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
            """
            Consulta un usuario y retorna un objeto patente.
            - No falla el proceso completo si un user falla.
            """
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

        # Orden alfabético por surname para dropdowns UX-friendly
        patentes.sort(key=lambda x: (x.get("surname") or "").lower())

        self._PATENTES_CACHE["data"] = patentes
        self._PATENTES_CACHE["timestamp"] = now
        return patentes

    # =========================
    # TIME PARSE
    # =========================
    def _parse_time(self, utc_str: str):
        """
        Convierte un utc ISO string a timestamp (segundos) para sorting estable.

        Args:
            utc_str (str): ejemplo "2026-02-12T12:34:56Z"

        Returns:
            float|str: timestamp si parsea, si no parsea retorna el original.
        """
        try:
            return datetime.fromisoformat(utc_str.replace("Z", "+00:00")).timestamp()
        except Exception:
            return utc_str

    # =========================
    # DETECCIÓN: KEYS DE TEMPERATURAS (RAW)
    # =========================
    def _looks_like_temperature_key(self, key: str) -> bool:
        """
        Heurística para decidir si una variable (raw key) corresponde a temperatura.

        Filtra:
        - keys con "template" (ruido)
        Acepta:
        - contiene "temperatura"
        - contiene "dallasTemperature"
        - empieza con "temp"
        - contiene " temp" (casos raros)

        Args:
            key (str)

        Returns:
            bool
        """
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

        Args:
            key (str)

        Returns:
            int|None: número encontrado o None si no hay dígitos.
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
        Normaliza cualquier raw_key a formato estándar: temperatura_N

        Reglas:
        - Si trae número y está libre => usa ese número.
        - Si trae número pero ya está ocupado => asigna el siguiente libre.
        - Si NO trae número => asigna el siguiente libre desde 1.

        ¿Por qué used_indexes?
        - Para evitar colisiones cuando distintas raw keys terminan mapeando al mismo N.

        Args:
            raw_key (str): key original de GPS Gate
            used_indexes (set[int]): índices ya utilizados para esta normalización

        Returns:
            str: temperatura_N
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
        Extrae keys ya normalizadas (temperatura_*) desde rows aplanados.

        Útil cuando ya obtuviste rows (histórico/actual) y quieres poblar el dropdown
        sin volver a consultar GPS Gate.

        Args:
            rows (list[dict])

        Returns:
            list[str]: keys ordenadas por N. Sin límite.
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
        Detecta variables de temperatura mirando el último track (tracks[-1]) de un sample
        de patentes del grupo.

        Motivo:
        - Es rápido y sirve como "sugerencia" de variables disponibles para dropdown.
        - No recorre histórico por fechas; solo lee variables del último track.

        Cache:
        - TTL: temp_keys_ttl
        - sample size: temp_keys_sample_size

        Returns:
            list[str]: keys normalizadas (temperatura_1..temperatura_N)

        Fallback:
            - Si no hay patentes o no se detectan keys => ["temperatura_1"]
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
            """
            Lee variables del último track de un user_id.
            Retorna dict variables o None si falla.
            """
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

        # Compat "clásica" primero (si existen raw keys típicas)
        if "temperatura1" in found_raw or "dallasTemperature1" in found_raw:
            used.add(1)
            normalized.add("temperatura_1")
        if "temperatura2" in found_raw or "dallasTemperature2" in found_raw:
            used.add(2)
            normalized.add("temperatura_2")

        # Normalización sin límite para el resto de keys detectadas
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
        """
        Retorna keys (temperatura_*) detectadas desde datos reales del rango.

        Uso:
        - Dropdown cuando el usuario ya eligió rango/usuarios.
        - Más confiable que sample de últimos tracks.

        Cache:
        - Key: (user_id, from_date, to_date)
        - TTL: temp_keys_range_ttl (rápido)

        Args:
            user_id (int)
            from_date (str): ISO date/datetime compatible con datetime.fromisoformat
            to_date (str)

        Returns:
            list[str]
        """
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
        """
        Alias simple para dropdown genérico basado en últimos tracks.
        """
        return self.get_temperature_keys_from_last_tracks()

    # =========================
    # EXTRACT: MULTI TEMPS
    # =========================
    def _extract_temperatures_dict(self, variables: dict):
        """
        Extrae temperaturas desde `variables` (GPS Gate track variables) y retorna:

        - temps: dict dinámico NORMALIZADO: {"temperatura_1": x, "temperatura_2": y, ...}
        - t1, t2: compat clásica (temperatura_1 y temperatura_2)
        - variables_disponibles: lista de keys cuya temperatura NO es None

        Reglas:
        - Siempre setea temperatura_1 y temperatura_2 (aunque sean None) por compat.
        - Luego agrega variables adicionales detectadas por heurística.
        - Fallback: si ninguna tiene valor => variables_disponibles = ["temperatura_1"]

        Args:
            variables (dict): variables del track.

        Returns:
            (temps: dict, t1: any, t2: any, variables_disponibles: list[str])
        """
        variables = variables or {}
        temps = {}
        used = set()

        # Compat clásica
        t1 = variables.get("temperatura1")
        if t1 is None:
            t1 = variables.get("dallasTemperature1")

        t2 = variables.get("temperatura2")
        if t2 is None:
            t2 = variables.get("dallasTemperature2")

        temps["temperatura_1"] = t1
        temps["temperatura_2"] = t2
        used.update({1, 2})

        # Dinámicas sin límite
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
        """
        Aplana todas las temperaturas dinámicas al root del row.

        ¿Por qué?
        - Permite que una tabla Vue renderice columnas dinámicas automáticamente,
          sin tener que entrar a row["temperaturas"].
        """
        for k, v in (temps or {}).items():
            if isinstance(k, str) and k.startswith("temperatura_"):
                row[k] = v

    # =========================
    # (NUEVO) FILTRO DE ROWS POR KEYS
    # Útil para reportes: mostrar solo variables seleccionadas
    # =========================
    def filter_rows_by_keys(self, rows, keys):
        """
        Filtra rows para dejar SOLO las keys temperatura_* indicadas en `keys`.

        Mantiene siempre:
        - fecha_hora
        - variables_disponibles (recalculado)
        - temperaturas (dict filtrado) si existe

        Args:
            rows (list[dict])
            keys (list[str]|None): si vacío, retorna rows sin cambios

        Returns:
            list[dict]: rows filtrados.
        """
        if not keys:
            return rows

        allowed = set(keys)
        out = []
        for r in rows or []:
            if not isinstance(r, dict):
                continue

            nr = dict(r)

            # Limpiar temperatura_* no permitidas
            for k in list(nr.keys()):
                if (
                    isinstance(k, str)
                    and k.startswith("temperatura_")
                    and k not in allowed
                ):
                    nr.pop(k, None)

            # Filtrar dict temperaturas si existe
            temps = nr.get("temperaturas")
            if isinstance(temps, dict):
                nr["temperaturas"] = {k: v for k, v in temps.items() if k in allowed}

            # Recalcular disponibles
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
        """
        Obtiene tracks de un día y los transforma a rows normalizados.

        Args:
            user_id (int)
            date (str): YYYY-MM-DD (se envía a GPS Gate como ?Date=...)
            order (str): asc|desc

        Returns:
            list[dict]: rows con:
              - fecha_hora (Chile)
              - temperatura_1 / temperatura_2 (compat)
              - temperaturas (dict completo normalizado)
              - variables_disponibles
              - + aplanado temperatura_N al root
        """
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
        """
        Obtiene tracks en un rango de fechas (inclusive) consultando día por día.

        Implementación:
        - Convierte from_date/to_date con datetime.fromisoformat
        - Itera desde inicio hasta fin (inclusive) en pasos de 1 día
        - Para cada día: consulta tracks?Date=YYYY-MM-DD
        - Transforma tracks a rows normalizados y luego ordena globalmente

        Args:
            user_id (int)
            from_date (str): ISO date/datetime (ej: "2026-02-01" o "2026-02-01T00:00:00")
            to_date (str)
            order (str): asc|desc

        Returns:
            list[dict]: mismo formato que get_temperaturas()
        """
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
        """
        Obtiene "tiempo real" consultando el último track de cada patente del grupo.

        Cache:
        - TTL: temps_ttl
        - Evita bombardear GPS Gate si la UI refresca cada pocos segundos.

        Returns:
            list[dict]: filas por user_id con:
              - user_id, surname, fecha_hora
              - temperatura_1 / temperatura_2 (compat)
              - temperaturas (dict)
              - variables_disponibles
              - + aplanado temperatura_N al root
        """
        now = time.time()
        if (
            self._TEMPS_CACHE["data"] is not None
            and now - self._TEMPS_CACHE["timestamp"] < self._TEMPS_TTL
        ):
            return self._TEMPS_CACHE["data"]

        patentes = self.get_patentes()
        resultados = []

        def fetch_last(p):
            """
            Worker por patente:
            - obtiene tracks
            - toma el último track
            - normaliza temperaturas
            - retorna row o None
            """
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
