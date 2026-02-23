import { useState, useEffect } from 'react'
import { Card, Button, Input, message, Steps, Spin, Alert } from 'antd'
import { SafetyOutlined, QrcodeOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { authService } from '@/services/authService'
import { useAuthStore } from '@/store/authStore'
import type { TwoFactorSetup as TwoFactorSetupData } from '@/types/admin'

export default function TwoFactorSetup() {
  const [current, setCurrent] = useState(0)
  const [loading, setLoading] = useState(false)
  const [setupData, setSetupData] = useState<TwoFactorSetupData | null>(null)
  const [code, setCode] = useState('')
  const { admin, updateAdmin } = useAuthStore()

  useEffect(() => {
    if (admin?.totp_enabled) {
      setCurrent(2)
    }
  }, [admin])

  const handleSetup = async () => {
    setLoading(true)
    try {
      const data = await authService.setup2FA()
      setSetupData(data)
      setCurrent(1)
    } catch (error: unknown) {
      const err = error as { response?: { data?: { message?: string } } }
      message.error(err.response?.data?.message || 'Failed to setup 2FA')
    } finally {
      setLoading(false)
    }
  }

  const handleVerify = async () => {
    if (code.length !== 6) {
      message.error('Please enter a valid 6-digit code')
      return
    }

    setLoading(true)
    try {
      await authService.enable2FA(code)
      message.success('2FA enabled successfully')
      if (admin) {
        updateAdmin({ ...admin, totp_enabled: true })
      }
      setCurrent(2)
    } catch (error: unknown) {
      const err = error as { response?: { data?: { message?: string } } }
      message.error(err.response?.data?.message || 'Invalid verification code')
    } finally {
      setLoading(false)
    }
  }

  const handleDisable = async () => {
    setLoading(true)
    try {
      await authService.disable2FA()
      message.success('2FA disabled')
      if (admin) {
        updateAdmin({ ...admin, totp_enabled: false })
      }
      setCurrent(0)
      setSetupData(null)
      setCode('')
    } catch (error: unknown) {
      const err = error as { response?: { data?: { message?: string } } }
      message.error(err.response?.data?.message || 'Failed to disable 2FA')
    } finally {
      setLoading(false)
    }
  }

  const steps = [
    {
      title: 'Start Setup',
      icon: <SafetyOutlined />,
    },
    {
      title: 'Scan QR Code',
      icon: <QrcodeOutlined />,
    },
    {
      title: 'Complete',
      icon: <CheckCircleOutlined />,
    },
  ]

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>Two-Factor Authentication</h2>

      <Steps current={current} items={steps} style={{ marginBottom: 32 }} />

      <Card>
        {current === 0 && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <SafetyOutlined style={{ fontSize: 64, color: '#1890ff', marginBottom: 24 }} />
            <h3>Enhance Your Account Security</h3>
            <p style={{ color: '#666', marginBottom: 24 }}>
              Two-factor authentication adds an extra layer of security to your account.
              You will need Google Authenticator app on your mobile device.
            </p>
            <Button type="primary" size="large" onClick={handleSetup} loading={loading}>
              Setup 2FA
            </Button>
          </div>
        )}

        {current === 1 && setupData && (
          <div style={{ textAlign: 'center', padding: '20px 0' }}>
            <h3>Scan QR Code with Google Authenticator</h3>
            <div style={{ margin: '24px 0' }}>
              <img
                src={`data:image/png;base64,${setupData.qr_code_base64}`}
                alt="2FA QR Code"
                style={{ maxWidth: 200 }}
              />
            </div>
            <Alert
              message="Manual Entry Code"
              description={setupData.secret}
              type="info"
              style={{ marginBottom: 24, maxWidth: 400, margin: '0 auto 24px' }}
            />
            <div style={{ maxWidth: 300, margin: '0 auto' }}>
              <p style={{ marginBottom: 8 }}>Enter the 6-digit code from the app:</p>
              <Input
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="000000"
                maxLength={6}
                style={{ textAlign: 'center', letterSpacing: 8, fontSize: 20, marginBottom: 16 }}
              />
              <Button
                type="primary"
                block
                onClick={handleVerify}
                loading={loading}
                disabled={code.length !== 6}
              >
                Verify & Enable
              </Button>
            </div>
          </div>
        )}

        {current === 2 && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <CheckCircleOutlined style={{ fontSize: 64, color: '#52c41a', marginBottom: 24 }} />
            <h3>2FA is Enabled</h3>
            <p style={{ color: '#666', marginBottom: 24 }}>
              Your account is protected with two-factor authentication.
            </p>
            <Button danger onClick={handleDisable} loading={loading}>
              Disable 2FA
            </Button>
          </div>
        )}

        {loading && current === 0 && (
          <div style={{ textAlign: 'center', padding: 40 }}>
            <Spin size="large" />
          </div>
        )}
      </Card>
    </div>
  )
}
