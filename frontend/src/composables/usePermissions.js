export function usePermissions() {
  const user = JSON.parse(localStorage.getItem("user") || "{}")

  const permissions = user.permissions || []

  function canModule(permission) {
    return permissions.includes(permission)
  }

  return {
    canModule,
    permissions
  }
}
