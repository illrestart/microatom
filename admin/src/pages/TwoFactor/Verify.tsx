import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { Form, Input, Button, Card, message } from 'antd'
import { SafetyOutlined } from '@ant-design/icons'
import { authService } from '@/services/authService'
import { useAuthStore } from '@/store/authStore'

export default function TwoFactorVerify() {
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { setAuth } = useAuthStore()

  const tempToken = (location.state as { tempToken?: string })?.tempToken

  if (!tempToken) {
    navigate('/login')
    return null
  }

  const handleSubmit = async (values: { code: string }) => {
    setLoading(true)
    try {
      const result = await authService.verify2FA(tempToken, values.code)

      if (result.access_token && result.refresh_token && result.admin) {
        setAuth(result.access_token, result.refresh_token, result.admin)
        message.success('Verification successful')
        navigate('/')
      } else {
        message.error('Verification failed')
      }
    } catch (error: unknown) {
      const err = error as { response?: { data?: { message?: string } } }
      message.error(err.response?.data?.message || 'Invalid verification code')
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
          <SafetyOutlined style={{ fontSize: 48, color: '#1890ff' }} />
          <h2 style={{ marginTop: 16 }}>Two-Factor Authentication</h2>
          <p style={{ color: '#666' }}>
            Enter the 6-digit code from Google Authenticator
          </p>
        </div>

        <Form
          name="2fa-verify"
          onFinish={handleSubmit}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="code"
            rules={[
              { required: true, message: 'Please enter verification code' },
              { len: 6, message: 'Code must be 6 digits' },
            ]}
          >
            <Input
              prefix={<SafetyOutlined />}
              placeholder="000000"
              maxLength={6}
              style={{ textAlign: 'center', letterSpacing: 8, fontSize: 20 }}
            />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              Verify
            </Button>
          </Form.Item>

          <Button type="link" onClick={() => navigate('/login')} block>
            Back to Login
          </Button>
        </Form>
      </Card>
    </div>
  )
}
