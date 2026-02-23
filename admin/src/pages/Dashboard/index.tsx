import { Card, Row, Col, Statistic } from 'antd'
import { UserOutlined, SafetyOutlined, TeamOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { useAuthStore } from '@/store/authStore'

export default function Dashboard() {
  const { admin } = useAuthStore()

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>Dashboard</h2>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Total Users"
              value={128}
              prefix={<TeamOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Active Users"
              value={96}
              prefix={<UserOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="New Today"
              value={12}
              prefix={<CheckCircleOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="Security Status"
              value={admin?.totp_enabled ? 'Protected' : 'At Risk'}
              prefix={<SafetyOutlined />}
              valueStyle={{ color: admin?.totp_enabled ? '#3f8600' : '#cf1322' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="Welcome">
            <p>Welcome to MicroAtom Admin Dashboard!</p>
            <p style={{ marginTop: 16 }}>
              <strong>Logged in as:</strong> {admin?.username}
            </p>
            <p>
              <strong>Email:</strong> {admin?.email}
            </p>
            <p>
              <strong>Role:</strong> {admin?.role}
            </p>
            <p>
              <strong>2FA Status:</strong>{' '}
              {admin?.totp_enabled ? (
                <span style={{ color: '#52c41a' }}>Enabled</span>
              ) : (
                <span style={{ color: '#ff4d4f' }}>Disabled</span>
              )}
            </p>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="Quick Actions">
            <p>Manage your application from here:</p>
            <ul style={{ marginTop: 16, paddingLeft: 20 }}>
              <li>View and manage users</li>
              <li>Configure 2FA settings</li>
              <li>Monitor system health</li>
              <li>Review activity logs</li>
            </ul>
          </Card>
        </Col>
      </Row>
    </div>
  )
}
