import { useEffect, useState } from 'react'
import {
  Button,
  Card,
  Checkbox,
  ConfigProvider,
  Form,
  Input,
  Layout,
  Menu,
  Modal,
  Popconfirm,
  Space,
  Spin,
  Table,
  Typography,
  message,
} from 'antd'
import {
  BrowserRouter,
  Link,
  Navigate,
  Route,
  Routes,
  useLocation,
  useNavigate,
} from 'react-router-dom'
import {
  createTodo,
  deleteTodo,
  getCurrentUser,
  getTodos,
  login,
  logout,
  updateTodo,
} from './api'

const { Header, Content, Sider } = Layout

function LoginPage({ onLogin, user }) {
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function handleFinish(values) {
    setLoading(true)
    try {
      const currentUser = await login(values)
      onLogin(currentUser)
      message.success('登录成功')
      navigate('/')
    } catch (error) {
      message.error(error.message)
    } finally {
      setLoading(false)
    }
  }

  if (user) {
    return <Navigate to="/" replace />
  }

  return (
    <div className="login-page">
      <Card title="登录" className="login-card">
        <Form
          layout="vertical"
          initialValues={{ username: 'admin', password: '123456' }}
          onFinish={handleFinish}
        >
          <Form.Item
            label="用户名"
            name="username"
            rules={[{ required: true, message: '请输入用户名' }]}
          >
            <Input placeholder="admin" />
          </Form.Item>
          <Form.Item
            label="密码"
            name="password"
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password placeholder="123456" />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={loading} block>
            登录
          </Button>
        </Form>
      </Card>
    </div>
  )
}

function AppLayout({ user, onLogout }) {
  const navigate = useNavigate()
  const location = useLocation()

  async function handleLogout() {
    await logout()
    onLogout()
    message.success('已退出登录')
    navigate('/login')
  }

  const selectedKey = location.pathname === '/todos' ? '/todos' : '/'

  return (
    <Layout className="app-layout">
      <Sider>
        <div className="logo">Hello World</div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={[
            { key: '/', label: <Link to="/">首页</Link> },
            { key: '/todos', label: <Link to="/todos">任务列表</Link> },
          ]}
        />
      </Sider>
      <Layout>
        <Header className="app-header">
          <span>当前用户：{user.username}</span>
          <Button onClick={handleLogout}>退出登录</Button>
        </Header>
        <Content className="app-content">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/todos" element={<TodoPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  )
}

function HomePage() {
  return (
    <Card>
      <Typography.Title level={2}>首页</Typography.Title>
      <Typography.Paragraph>
        这是一个前后端分离的 Flask + React + Ant Design 任务管理示例。
      </Typography.Paragraph>
      <Typography.Paragraph>
        后端提供登录和任务 CRUD API，前端通过 Vite 代理访问 Python 服务。
      </Typography.Paragraph>
    </Card>
  )
}

function TodoPage() {
  const [todos, setTodos] = useState([])
  const [loading, setLoading] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingTodo, setEditingTodo] = useState(null)
  const [form] = Form.useForm()

  async function loadTodos() {
    setLoading(true)
    try {
      const data = await getTodos()
      setTodos(data)
    } catch (error) {
      message.error(error.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let ignore = false

    getTodos()
      .then((data) => {
        if (!ignore) {
          setTodos(data)
        }
      })
      .catch((error) => {
        if (!ignore) {
          message.error(error.message)
        }
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false)
        }
      })

    return () => {
      ignore = true
    }
  }, [])

  function openCreateModal() {
    setEditingTodo(null)
    form.resetFields()
    form.setFieldsValue({ task: '', done: false })
    setModalOpen(true)
  }

  function openEditModal(todo) {
    setEditingTodo(todo)
    form.setFieldsValue(todo)
    setModalOpen(true)
  }

  async function handleSubmit() {
    const values = await form.validateFields()

    try {
      if (editingTodo) {
        await updateTodo(editingTodo.id, values)
        message.success('修改成功')
      } else {
        await createTodo(values)
        message.success('新增成功')
      }
      setModalOpen(false)
      loadTodos()
    } catch (error) {
      message.error(error.message)
    }
  }

  async function handleDelete(todoId) {
    try {
      await deleteTodo(todoId)
      message.success('删除成功')
      loadTodos()
    } catch (error) {
      message.error(error.message)
    }
  }

  const columns = [
    { title: 'ID', dataIndex: 'id', width: 80 },
    { title: '任务', dataIndex: 'task' },
    {
      title: '状态',
      dataIndex: 'done',
      render: (done) => (done ? '已完成' : '进行中'),
    },
    {
      title: '操作',
      width: 180,
      render: (_, record) => (
        <Space>
          <Button type="link" onClick={() => openEditModal(record)}>
            编辑
          </Button>
          <Popconfirm
            title="确认删除这条任务？"
            okText="删除"
            cancelText="取消"
            onConfirm={() => handleDelete(record.id)}
          >
            <Button type="link" danger>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <Card
      title="任务列表"
      extra={
        <Button type="primary" onClick={openCreateModal}>
          新增任务
        </Button>
      }
    >
      <Table
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={todos}
        pagination={false}
      />
      <Modal
        title={editingTodo ? '编辑任务' : '新增任务'}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={handleSubmit}
        okText="保存"
        cancelText="取消"
      >
        <Form form={form} layout="vertical">
          <Form.Item
            label="任务"
            name="task"
            rules={[{ required: true, message: '请输入任务内容' }]}
          >
            <Input />
          </Form.Item>
          <Form.Item name="done" valuePropName="checked">
            <Checkbox>已完成</Checkbox>
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

function ProtectedRoute({ user, children }) {
  if (!user) {
    return <Navigate to="/login" replace />
  }

  return children
}

function AppRoutes() {
  const [user, setUser] = useState(null)
  const [checkingAuth, setCheckingAuth] = useState(true)

  useEffect(() => {
    getCurrentUser()
      .then((currentUser) => setUser(currentUser))
      .catch(() => setUser(null))
      .finally(() => setCheckingAuth(false))
  }, [])

  if (checkingAuth) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    )
  }

  return (
    <Routes>
      <Route path="/login" element={<LoginPage user={user} onLogin={setUser} />} />
      <Route
        path="/*"
        element={
          <ProtectedRoute user={user}>
            <AppLayout user={user} onLogout={() => setUser(null)} />
          </ProtectedRoute>
        }
      />
    </Routes>
  )
}

function App() {
  return (
    <ConfigProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </ConfigProvider>
  )
}

export default App
