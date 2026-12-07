import axios from 'axios'

const BASE = '/api'

export const api = {
  /**
   * Send a chat message (optionally with document text).
   */
  chat: (message, documentText = '', regulation = 'GDPR') =>
    axios.post(`${BASE}/chat`, { message, document_text: documentText, regulation }),

  /**
   * Upload a document file for analysis.
   */
  uploadDocument: (file, task = 'review', regulation = 'GDPR') => {
    const form = new FormData()
    form.append('file', file)
    form.append('task', task)
    form.append('regulation', regulation)
    return axios.post(`${BASE}/upload-document`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  /**
   * Reset conversation history on the server.
   */
  resetConversation: () => axios.post(`${BASE}/reset`),

  /**
   * List available agents.
   */
  listAgents: () => axios.get(`${BASE}/agents`),

  /**
   * Health check.
   */
  health: () => axios.get(`${BASE}/health`),
}
