const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
const ACCESS_KEY = 'sma_move_access_token'

export const tokenStore = {
  get: () => sessionStorage.getItem(ACCESS_KEY),
  set: token => sessionStorage.setItem(ACCESS_KEY, token),
  clear: () => sessionStorage.removeItem(ACCESS_KEY),
}

export async function api(path, { method = 'GET', body, signal } = {}) {
  if (!API_BASE) throw new Error('The SMA-Move API URL is not configured. Set VITE_API_BASE_URL in .env.local.')
  const token = tokenStore.get()
  const response = await fetch(`${API_BASE}/${path.replace(/^\//, '')}`, {
    method,
    signal,
    headers: {
      Accept: 'application/json',
      ...(body ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  })
  const result = await response.json().catch(() => ({}))
  if (!response.ok || result.success === false) {
    if (response.status === 401) tokenStore.clear()
    throw new Error(result.message || `SMA-Move API request failed (${response.status}).`)
  }
  return result.data
}

export const endpoints = {
  login: 'auth/login.php',
  signup: 'auth/signup.php',
  me: 'auth/me.php',
  logout: 'auth/logout.php',
  forgotPassword: 'auth/forgot_password.php',
  resetPassword: 'auth/reset_password.php',
  dashboard: 'patient/dashboard.php',
  careTasks: 'careplan/tasks.php',
  toggleTask: 'careplan/toggle_task.php',
  createTask: 'careplan/create_task.php',
  appointments: 'appointments/list.php',
  journal: 'journal/list.php',
  createJournal: 'journal/create.php',
  moveTrack: 'movetrack/sessions.php',
  documents: 'documents/list.php',
  caregiverPatients: 'caregiver/patients.php',
  professionalPatients: 'professional/patients.php',
  professionalStatus: 'professional/verification_status.php',
}
