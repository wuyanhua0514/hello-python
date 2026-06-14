async function request(path, options = {}) {
  const response = await fetch(path, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.error || '请求失败')
  }

  return data
}

export function login(values) {
  return request('/api/login', {
    method: 'POST',
    body: JSON.stringify(values),
  })
}

export function logout() {
  return request('/api/logout', {
    method: 'POST',
  })
}

export function getCurrentUser() {
  return request('/api/me')
}

export function getTodos() {
  return request('/api/todos')
}

export function createTodo(values) {
  return request('/api/todos', {
    method: 'POST',
    body: JSON.stringify(values),
  })
}

export function updateTodo(id, values) {
  return request(`/api/todos/${id}`, {
    method: 'PUT',
    body: JSON.stringify(values),
  })
}

export function deleteTodo(id) {
  return request(`/api/todos/${id}`, {
    method: 'DELETE',
  })
}
