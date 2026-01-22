import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { chatApi } from '../services/api'
import { ClockIcon, ChatBubbleLeftRightIcon } from '@heroicons/react/24/outline'
import LoadingSpinner from '../components/LoadingSpinner'
import { format, formatDistanceToNow } from 'date-fns'
import clsx from 'clsx'

export default function HistoryPage() {
  const [selectedSession, setSelectedSession] = useState(null)
  
  // Fetch sessions
  const { data: sessionsData, isLoading: loadingSessions } = useQuery({
    queryKey: ['sessions'],
    queryFn: chatApi.getSessions,
  })
  
  // Fetch history for selected session
  const { data: historyData, isLoading: loadingHistory } = useQuery({
    queryKey: ['history', selectedSession],
    queryFn: () => chatApi.getHistory(selectedSession),
    enabled: !!selectedSession,
  })
  
  // Fetch all history if no session selected
  const { data: allHistoryData, isLoading: loadingAllHistory } = useQuery({
    queryKey: ['allHistory'],
    queryFn: () => chatApi.getHistory(null, 100),
    enabled: !selectedSession,
  })
  
  const sessions = sessionsData?.sessions || []
  const history = selectedSession 
    ? historyData?.history || []
    : allHistoryData?.history || []
  
  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-800">Chat History</h1>
        <p className="text-sm text-slate-500">View your past conversations</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sessions sidebar */}
        <div className="lg:col-span-1">
          <div className="card sticky top-4">
            <h2 className="text-sm font-semibold text-slate-700 mb-3">Sessions</h2>
            
            {loadingSessions ? (
              <LoadingSpinner size="sm" />
            ) : sessions.length === 0 ? (
              <p className="text-sm text-slate-400">No sessions yet</p>
            ) : (
              <div className="space-y-2">
                <button
                  onClick={() => setSelectedSession(null)}
                  className={clsx(
                    "w-full text-left px-3 py-2 rounded-lg text-sm transition-colors",
                    !selectedSession
                      ? "bg-primary-50 text-primary-700"
                      : "hover:bg-slate-50 text-slate-600"
                  )}
                >
                  All Conversations
                </button>
                
                {sessions.map((session) => (
                  <button
                    key={session.session_id}
                    onClick={() => setSelectedSession(session.session_id)}
                    className={clsx(
                      "w-full text-left px-3 py-2 rounded-lg text-sm transition-colors",
                      selectedSession === session.session_id
                        ? "bg-primary-50 text-primary-700"
                        : "hover:bg-slate-50 text-slate-600"
                    )}
                  >
                    <div className="flex items-center justify-between">
                      <span className="truncate">
                        {session.session_id.slice(0, 8)}...
                      </span>
                      <span className="text-xs text-slate-400 ml-2">
                        {session.message_count}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">
                      {formatDistanceToNow(new Date(session.last_message), { addSuffix: true })}
                    </p>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
        
        {/* History list */}
        <div className="lg:col-span-3">
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-slate-800">
                {selectedSession ? 'Session History' : 'All Conversations'}
              </h2>
              <span className="text-sm text-slate-500">
                {history.length} messages
              </span>
            </div>
            
            {(loadingHistory || loadingAllHistory) ? (
              <div className="py-12">
                <LoadingSpinner />
              </div>
            ) : history.length === 0 ? (
              <div className="py-12 text-center">
                <ChatBubbleLeftRightIcon className="w-12 h-12 text-slate-300 mx-auto mb-3" />
                <p className="text-slate-500">No chat history yet</p>
                <p className="text-sm text-slate-400">Start a conversation to see it here</p>
              </div>
            ) : (
              <div className="space-y-4">
                {history.map((item) => (
                  <div key={item.id} className="border-b border-slate-100 pb-4 last:border-0">
                    {/* User message */}
                    <div className="mb-3">
                      <div className="flex items-center mb-1">
                        <span className="text-xs font-medium text-primary-600">You</span>
                        <span className="text-xs text-slate-400 ml-2">
                          {format(new Date(item.created_at), 'MMM d, h:mm a')}
                        </span>
                      </div>
                      <p className="text-sm text-slate-800 bg-primary-50 rounded-lg p-3">
                        {item.message}
                      </p>
                    </div>
                    
                    {/* Bot response */}
                    <div>
                      <div className="flex items-center mb-1">
                        <span className="text-xs font-medium text-slate-600">Assistant</span>
                      </div>
                      <p className="text-sm text-slate-700 bg-slate-50 rounded-lg p-3 whitespace-pre-wrap">
                        {item.response}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
