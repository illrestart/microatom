import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Form, Input, Button, Card, message } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { authService } from '@/services/authService'
import { useAuthStore } from '@/store/authStore'

interface LoginFormData {
  username: string
  password: string
}

export default function Login() {
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  const handleSubmit = async (values: LoginFormData) => {
    setLoading(true)
    try {
      const result = await authService.login(values.username, values.password)

      if (result.requires_2fa && result.temp_token) {
        // Redirect to 2FA verification
        navigate('/2fa/verify', { state: { tempToken: result.temp_token } })
      } else if (result.access_token && result.refresh_token && result.admin) {
        // Login successful without 2FA
        setAuth(result.access_token, result.refresh_token, result.admin)
        message.success('Login successful')
        navigate('/')
      } else {
        message.error('Login failed')
      }
    } catch (error: unknown) {
      const err = error as { response?: { data?: { message?: string } } }
      message.error(err.response?.data?.message || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#f0f2f5',
      }}
    >
      <Card style={{ width: 400 }}>
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <h1 style={{ fontSize: 28, fontWeight: 'bold', color: '#1890ff' }}>
            MicroAtom Admin
          </h1>
          <p style={{ color: '#666' }}>Sign in to your admin account</p>
        </div>

        <Form
          name="login"
          onFinish={handleSubmit}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: 'Please enter your username' }]}
          >
            <Input prefix={<UserOutlined />} placeholder="Username" />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: 'Please enter your password' }]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="Password" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              Sign In
            </Button>
          </Form.Item>
        </Form>

        <p style={{ textAlign: 'center', color: '#999', fontSize: 12 }}>
          Default: admin / admin123
        </p>
      </Card>
    </div>
  )
}
