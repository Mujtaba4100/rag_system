import { create } from 'zustand'

export const useChatStore = create((set, get) => ({
  messages: [],
  sessionId: null,
  isLoading: false,
  selectedPdfs: [],
  
  // Add a user message
  addUserMessage: (message) => {
    set((state) => ({
      messages: [...state.messages, {
        id: Date.now(),
        type: 'user',
        content: message,
        timestamp: new Date(),
      }],
    }))
  },
  
  // Add a bot response
  addBotMessage: (response, context) => {
    set((state) => ({
      messages: [...state.messages, {
        id: Date.now(),
        type: 'bot',
        content: response,
        context: context,
        timestamp: new Date(),
      }],
    }))
  },
  
  // Set session ID
  setSessionId: (sessionId) => {
    set({ sessionId })
  },
  
  // Set loading state
  setLoading: (isLoading) => {
    set({ isLoading })
  },
  
  // Set selected PDFs for filtering
  setSelectedPdfs: (pdfIds) => {
    set({ selectedPdfs: pdfIds })
  },
  
  // Clear chat
  clearChat: () => {
    set({
      messages: [],
      sessionId: null,
    })
  },
  
  // Start new session
  newSession: () => {
    set({
      messages: [],
      sessionId: null,
    })
  },
}))
