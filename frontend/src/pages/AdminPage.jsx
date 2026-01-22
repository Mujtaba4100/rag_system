import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { adminApi } from '../services/api'
import { 
  UsersIcon, 
  DocumentTextIcon, 
  ChatBubbleLeftRightIcon,
  CubeIcon,
  KeyIcon,
  TrashIcon 
} from '@heroicons/react/24/outline'
import LoadingSpinner from '../components/LoadingSpinner'
import toast from 'react-hot-toast'
import { format } from 'date-fns'
import clsx from 'clsx'

export default function AdminPage() {
  const [resetModal, setResetModal] = useState({ open: false, user: null })
  const [newPassword, setNewPassword] = useState('')
  const queryClient = useQueryClient()
  
  // Fetch stats
  const { data: stats, isLoading: loadingStats } = useQuery({
    queryKey: ['adminStats'],
    queryFn: adminApi.getStats,
  })
  
  // Fetch users
  const { data: usersData, isLoading: loadingUsers } = useQuery({
    queryKey: ['adminUsers'],
    queryFn: adminApi.listUsers,
  })
  
  // Reset password mutation
  const resetPasswordMutation = useMutation({
    mutationFn: ({ userId, password }) => adminApi.resetPassword(userId, password),
    onSuccess: () => {
      toast.success('Password reset successfully!')
      setResetModal({ open: false, user: null })
      setNewPassword('')
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to reset password')
    },
  })
  
  // Delete user mutation
  const deleteUserMutation = useMutation({
    mutationFn: (userId) => adminApi.deleteUser(userId),
    onSuccess: () => {
      queryClient.invalidateQueries(['adminUsers'])
      queryClient.invalidateQueries(['adminStats'])
      toast.success('User deleted successfully!')
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to delete user')
    },
  })
  
  const handleResetPassword = () => {
    if (!newPassword || newPassword.length < 6) {
      toast.error('Password must be at least 6 characters')
      return
    }
    resetPasswordMutation.mutate({
      userId: resetModal.user.id,
      password: newPassword,
    })
  }
  
  const users = usersData?.users || []
  
  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-800">Admin Dashboard</h1>
        <p className="text-sm text-slate-500">Manage users and view system statistics</p>
      </div>
      
      {/* Stats Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {loadingStats ? (
          Array(4).fill(0).map((_, i) => (
            <div key={i} className="card animate-pulse">
              <div className="h-16 bg-slate-100 rounded"></div>
            </div>
          ))
        ) : (
          <>
            <StatCard
              icon={UsersIcon}
              label="Total Users"
              value={stats?.total_users || 0}
              color="blue"
            />
            <StatCard
              icon={DocumentTextIcon}
              label="Total PDFs"
              value={stats?.total_pdfs || 0}
              color="green"
            />
            <StatCard
              icon={CubeIcon}
              label="Embeddings"
              value={stats?.total_embeddings || 0}
              color="purple"
            />
            <StatCard
              icon={ChatBubbleLeftRightIcon}
              label="Total Chats"
              value={stats?.total_chats || 0}
              color="orange"
            />
          </>
        )}
      </div>
      
      {/* Users Table */}
      <div className="card">
        <h2 className="text-lg font-semibold text-slate-800 mb-4">Users</h2>
        
        {loadingUsers ? (
          <div className="py-12">
            <LoadingSpinner />
          </div>
        ) : users.length === 0 ? (
          <p className="text-slate-500 text-center py-8">No users found</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-200">
                  <th className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase">User</th>
                  <th className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase">Role</th>
                  <th className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase">PDFs</th>
                  <th className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase">Chats</th>
                  <th className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase">Created</th>
                  <th className="text-right py-3 px-4 text-xs font-medium text-slate-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id} className="border-b border-slate-100 hover:bg-slate-50">
                    <td className="py-3 px-4">
                      <div>
                        <p className="text-sm font-medium text-slate-800">{user.username}</p>
                        <p className="text-xs text-slate-500">{user.email}</p>
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <span className={clsx(
                        "badge",
                        user.role === 'admin' ? "bg-purple-100 text-purple-700" : "bg-slate-100 text-slate-600"
                      )}>
                        {user.role}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-sm text-slate-600">{user.pdf_count}</td>
                    <td className="py-3 px-4 text-sm text-slate-600">{user.chat_count}</td>
                    <td className="py-3 px-4 text-sm text-slate-500">
                      {format(new Date(user.created_at), 'MMM d, yyyy')}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={() => setResetModal({ open: true, user })}
                        className="p-2 text-slate-400 hover:text-primary-600 transition-colors"
                        title="Reset Password"
                      >
                        <KeyIcon className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => {
                          if (confirm(`Are you sure you want to delete ${user.username}?`)) {
                            deleteUserMutation.mutate(user.id)
                          }
                        }}
                        className="p-2 text-slate-400 hover:text-red-600 transition-colors"
                        title="Delete User"
                        disabled={user.role === 'admin'}
                      >
                        <TrashIcon className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      
      {/* Reset Password Modal */}
      {resetModal.open && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold text-slate-800 mb-4">
              Reset Password for {resetModal.user?.username}
            </h3>
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="Enter new password"
              className="input mb-4"
            />
            <div className="flex justify-end gap-3">
              <button
                onClick={() => {
                  setResetModal({ open: false, user: null })
                  setNewPassword('')
                }}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={handleResetPassword}
                disabled={resetPasswordMutation.isPending}
                className="btn-primary"
              >
                {resetPasswordMutation.isPending ? <LoadingSpinner size="sm" /> : 'Reset Password'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({ icon: Icon, label, value, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
    orange: 'bg-orange-50 text-orange-600',
  }
  
  return (
    <div className="card">
      <div className="flex items-center">
        <div className={clsx("p-3 rounded-lg", colorClasses[color])}>
          <Icon className="w-6 h-6" />
        </div>
        <div className="ml-4">
          <p className="text-2xl font-bold text-slate-800">{value.toLocaleString()}</p>
          <p className="text-sm text-slate-500">{label}</p>
        </div>
      </div>
    </div>
  )
}
