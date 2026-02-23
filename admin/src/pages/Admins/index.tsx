import { useState, useEffect } from 'react'
import {
  Table,
  Card,
  Tag,
  Space,
  Button,
  message,
  Modal,
  Form,
  Input,
  Select,
  Popconfirm,
} from 'antd'
import { PlusOutlined, ReloadOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import api from '@/services/api'
import type { ColumnsType } from 'antd/es/table'
import { useAuthStore } from '@/store/authStore'

interface Admin {
  id: number
  uuid: string
  username: string
  email: string
  role: string
  status: string
  totp_enabled: boolean
  last_login_at: string | null
  created_at: string
}

interface AdminFormData {
  username: string
  email: string
  password?: string
  role: string
  status?: string
}

export default function Admins() {
  const [admins, setAdmins] = useState<Admin[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingAdmin, setEditingAdmin] = useState<Admin | null>(null)
  const [form] = Form.useForm()
  const { admin: currentAdmin } = useAuthStore()

  const fetchAdmins = async () => {
    setLoading(true)
    try {
      const response = await api.get('/admin/list')
      setAdmins(response.data.data)
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } }
      message.error(err.response?.data?.detail || 'Failed to fetch admins')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAdmins()
  }, [])

  const handleCreate = () => {
    setEditingAdmin(null)
    form.resetFields()
    form.setFieldsValue({ role: 'admin', status: 'active' })
    setModalVisible(true)
  }

  const handleEdit = (record: Admin) => {
    setEditingAdmin(record)
    form.setFieldsValue({
      username: record.username,
      email: record.email,
      role: record.role,
      status: record.status,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/admin/${id}`)
      message.success('Admin deleted successfully')
      fetchAdmins()
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } }
      message.error(err.response?.data?.detail || 'Failed to delete admin')
    }
  }

  const handleSubmit = async (values: AdminFormData) => {
    try {
      if (editingAdmin) {
        // Update
        const updateData: Partial<AdminFormData> = { ...values }
        if (!updateData.password) {
          delete updateData.password
        }
        await api.put(`/admin/${editingAdmin.id}`, updateData)
        message.success('Admin updated successfully')
      } else {
        // Create
        await api.post('/admin/create', values)
        message.success('Admin created successfully')
      }
      setModalVisible(false)
      fetchAdmins()
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } }
      message.error(err.response?.data?.detail || 'Operation failed')
    }
  }

  const columns: ColumnsType<Admin> = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
    },
    {
      title: 'Username',
      dataIndex: 'username',
      key: 'username',
    },
    {
      title: 'Email',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role) => (
        <Tag color={role === 'super_admin' ? 'gold' : role === 'admin' ? 'blue' : 'default'}>
          {role.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Tag color={status === 'active' ? 'green' : status === 'inactive' ? 'orange' : 'red'}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: '2FA',
      dataIndex: 'totp_enabled',
      key: 'totp_enabled',
      render: (enabled) => (
        <Tag color={enabled ? 'green' : 'default'}>{enabled ? 'Enabled' : 'Disabled'}</Tag>
      ),
    },
    {
      title: 'Last Login',
      dataIndex: 'last_login_at',
      key: 'last_login_at',
      render: (date) => (date ? new Date(date).toLocaleString() : '-'),
    },
    {
      title: 'Created At',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => new Date(date).toLocaleDateString(),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            size="small"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
            disabled={record.role === 'super_admin' && record.id !== currentAdmin?.id}
          >
            Edit
          </Button>
          <Popconfirm
            title="Are you sure to delete this admin?"
            onConfirm={() => handleDelete(record.id)}
            okText="Yes"
            cancelText="No"
            disabled={record.id === currentAdmin?.id || record.role === 'super_admin'}
          >
            <Button
              type="link"
              size="small"
              danger
              icon={<DeleteOutlined />}
              disabled={record.id === currentAdmin?.id || record.role === 'super_admin'}
            >
              Delete
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2>Admins Management</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchAdmins} loading={loading}>
            Refresh
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
            Add Admin
          </Button>
        </Space>
      </div>

      <Card>
        <Table
          columns={columns}
          dataSource={admins}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title={editingAdmin ? 'Edit Admin' : 'Create Admin'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="username"
            label="Username"
            rules={[{ required: true, message: 'Please enter username' }]}
          >
            <Input disabled={!!editingAdmin} />
          </Form.Item>

          <Form.Item
            name="email"
            label="Email"
            rules={[
              { required: true, message: 'Please enter email' },
              { type: 'email', message: 'Please enter a valid email' },
            ]}
          >
            <Input />
          </Form.Item>

          <Form.Item
            name="password"
            label={editingAdmin ? 'New Password (leave empty to keep current)' : 'Password'}
            rules={editingAdmin ? [] : [{ required: true, message: 'Please enter password' }]}
          >
            <Input.Password />
          </Form.Item>

          <Form.Item
            name="role"
            label="Role"
            rules={[{ required: true, message: 'Please select role' }]}
          >
            <Select>
              <Select.Option value="admin">Admin</Select.Option>
              <Select.Option value="moderator">Moderator</Select.Option>
              {currentAdmin?.role === 'super_admin' && (
                <Select.Option value="super_admin">Super Admin</Select.Option>
              )}
            </Select>
          </Form.Item>

          {editingAdmin && (
            <Form.Item name="status" label="Status">
              <Select>
                <Select.Option value="active">Active</Select.Option>
                <Select.Option value="inactive">Inactive</Select.Option>
                <Select.Option value="banned">Banned</Select.Option>
              </Select>
            </Form.Item>
          )}

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setModalVisible(false)}>Cancel</Button>
              <Button type="primary" htmlType="submit">
                {editingAdmin ? 'Update' : 'Create'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
