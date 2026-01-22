import { useState, useRef, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useChatStore } from '../store/chatStore'
import { chatApi, pdfApi } from '../services/api'
import { PaperAirplaneIcon, DocumentTextIcon, SparklesIcon } from '@heroicons/react/24/solid'
import { LoadingDots } from '../components/LoadingSpinner'
import ReactMarkdown from 'react-markdown'
import clsx from 'clsx'
import toast from 'react-hot-toast'

export default function ChatPage() {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  
  const { 
    messages, 
    sessionId, 
    isLoading, 
    selectedPdfs,
    addUserMessage, 
    addBotMessage, 
    setSessionId, 
    setLoading,
    setSelectedPdfs,
    newSession 
  } = useChatStore()
  
  // Fetch available PDFs
  const { data: pdfData } = useQuery({
    queryKey: ['pdfs'],
    queryFn: () => pdfApi.list(true),
  })
  
  const ingestedPdfs = pdfData?.pdfs?.filter(p => p.is_ingested) || []
  
  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])
  
  // Focus input on load
  useEffect(() => {
    inputRef.current?.focus()
  }, [])
  
  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!input.trim() || isLoading) return
    
    if (ingestedPdfs.length === 0) {
      toast.error('No PDFs available. Please upload and ingest a PDF first.')
      return
    }
    
    const message = input.trim()
    setInput('')
    addUserMessage(message)
    setLoading(true)
    
    try {
      const response = await chatApi.ask(
        message, 
        sessionId, 
        selectedPdfs.length > 0 ? selectedPdfs : null
      )
      
      addBotMessage(response.response, response.context_used)
      setSessionId(response.session_id)
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Failed to get response'
      toast.error(errorMessage)
      addBotMessage('Sorry, I encountered an error. Please try again.', [])
    } finally {
      setLoading(false)
    }
  }
  
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }
  
  const togglePdfFilter = (pdfId) => {
    if (selectedPdfs.includes(pdfId)) {
      setSelectedPdfs(selectedPdfs.filter(id => id !== pdfId))
    } else {
      setSelectedPdfs([...selectedPdfs, pdfId])
    }
  }
  
  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] lg:h-[calc(100vh-6rem)]">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Chat</h1>
          <p className="text-sm text-slate-500">Ask questions about your documents</p>
        </div>
        <button
          onClick={newSession}
          className="btn-secondary text-sm"
        >
          New Chat
        </button>
      </div>
      
      {/* PDF Filter */}
      {ingestedPdfs.length > 0 && (
        <div className="mb-4 p-3 bg-white rounded-lg border border-slate-200">
          <p className="text-xs font-medium text-slate-500 mb-2">Filter by PDF:</p>
          <div className="flex flex-wrap gap-2">
            {ingestedPdfs.map((pdf) => (
              <button
                key={pdf.id}
                onClick={() => togglePdfFilter(pdf.id)}
                className={clsx(
                  "inline-flex items-center px-3 py-1 rounded-full text-xs font-medium transition-colors",
                  selectedPdfs.includes(pdf.id)
                    ? "bg-primary-100 text-primary-700"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                )}
              >
                <DocumentTextIcon className="w-3 h-3 mr-1" />
                {pdf.original_filename}
              </button>
            ))}
            {selectedPdfs.length > 0 && (
              <button
                onClick={() => setSelectedPdfs([])}
                className="text-xs text-slate-500 hover:text-slate-700"
              >
                Clear filter
              </button>
            )}
          </div>
        </div>
      )}
      
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto bg-white rounded-xl border border-slate-200 p-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <SparklesIcon className="w-12 h-12 text-primary-200 mb-4" />
            <h3 className="text-lg font-medium text-slate-800 mb-2">Start a conversation</h3>
            <p className="text-sm text-slate-500 max-w-md">
              Ask questions about your uploaded PDFs. The AI will search through your documents
              and provide relevant answers.
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.map((msg) => (
              <div key={msg.id} className={clsx(
                "flex",
                msg.type === 'user' ? "justify-end" : "justify-start"
              )}>
                <div className={msg.type === 'user' ? 'chat-message-user' : 'chat-message-bot'}>
                  {msg.type === 'bot' ? (
                    <div className="prose prose-sm max-w-none">
                      <ReactMarkdown>{msg.content}</ReactMarkdown>
                    </div>
                  ) : (
                    <p>{msg.content}</p>
                  )}
                  
                  {/* Context sources for bot messages */}
                  {msg.type === 'bot' && msg.context?.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-slate-200">
                      <p className="text-xs font-medium text-slate-500 mb-2">Sources:</p>
                      <div className="space-y-1">
                        {msg.context.slice(0, 3).map((ctx, i) => (
                          <div key={i} className="text-xs text-slate-500 bg-slate-50 px-2 py-1 rounded">
                            📄 {ctx.pdf_filename} ({(ctx.similarity_score * 100).toFixed(1)}% match)
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex justify-start">
                <div className="chat-message-bot">
                  <LoadingDots />
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>
      
      {/* Input Area */}
      <form onSubmit={handleSubmit} className="mt-4">
        <div className="flex items-end gap-3">
          <div className="flex-1 relative">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={ingestedPdfs.length === 0 
                ? "Upload and ingest a PDF to start chatting..." 
                : "Type your question..."
              }
              disabled={isLoading || ingestedPdfs.length === 0}
              className="input resize-none pr-12 min-h-[48px] max-h-32"
              rows={1}
            />
          </div>
          <button
            type="submit"
            disabled={isLoading || !input.trim() || ingestedPdfs.length === 0}
            className="btn-primary h-12 w-12 flex items-center justify-center"
          >
            <PaperAirplaneIcon className="w-5 h-5" />
          </button>
        </div>
      </form>
    </div>
  )
}
