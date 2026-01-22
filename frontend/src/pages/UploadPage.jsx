import { useState, useCallback } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useDropzone } from 'react-dropzone'
import { pdfApi } from '../services/api'
import { 
  CloudArrowUpIcon, 
  DocumentTextIcon, 
  TrashIcon,
  ArrowPathIcon,
  CheckCircleIcon,
  XCircleIcon 
} from '@heroicons/react/24/outline'
import LoadingSpinner from '../components/LoadingSpinner'
import toast from 'react-hot-toast'
import clsx from 'clsx'
import { format } from 'date-fns'

export default function UploadPage() {
  const [isPublic, setIsPublic] = useState(false)
  const queryClient = useQueryClient()
  
  // Fetch PDFs
  const { data: pdfData, isLoading: loadingPdfs } = useQuery({
    queryKey: ['pdfs'],
    queryFn: () => pdfApi.list(true),
  })
  
  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: (file) => pdfApi.upload(file, isPublic),
    onSuccess: () => {
      queryClient.invalidateQueries(['pdfs'])
      toast.success('PDF uploaded successfully!')
    },
    onError: (error) => {
      const message = error.response?.data?.detail || 'Upload failed'
      toast.error(message)
    },
  })
  
  // Ingest mutation
  const ingestMutation = useMutation({
    mutationFn: (pdfId) => pdfApi.ingest(pdfId),
    onSuccess: (data) => {
      queryClient.invalidateQueries(['pdfs'])
      toast.success(`Created ${data.chunks_created} embeddings!`)
    },
    onError: (error) => {
      const message = error.response?.data?.detail || 'Ingestion failed'
      toast.error(message)
    },
  })
  
  // Delete mutation
  const deleteMutation = useMutation({
    mutationFn: (pdfId) => pdfApi.delete(pdfId),
    onSuccess: () => {
      queryClient.invalidateQueries(['pdfs'])
      toast.success('PDF deleted successfully!')
    },
    onError: (error) => {
      const message = error.response?.data?.detail || 'Delete failed'
      toast.error(message)
    },
  })
  
  // Dropzone config
  const onDrop = useCallback((acceptedFiles) => {
    acceptedFiles.forEach(file => {
      if (file.type === 'application/pdf') {
        uploadMutation.mutate(file)
      } else {
        toast.error('Only PDF files are allowed')
      }
    })
  }, [uploadMutation, isPublic])
  
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 5,
  })
  
  const formatFileSize = (bytes) => {
    if (!bytes) return 'N/A'
    const mb = bytes / (1024 * 1024)
    return mb.toFixed(2) + ' MB'
  }
  
  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-800">Upload PDFs</h1>
        <p className="text-sm text-slate-500">Upload and process PDF documents for the chatbot</p>
      </div>
      
      {/* Upload Area */}
      <div className="card mb-6">
        <div
          {...getRootProps()}
          className={clsx(
            "border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors",
            isDragActive 
              ? "border-primary-400 bg-primary-50" 
              : "border-slate-300 hover:border-primary-400 hover:bg-slate-50"
          )}
        >
          <input {...getInputProps()} />
          <CloudArrowUpIcon className="w-12 h-12 text-slate-400 mx-auto mb-4" />
          {isDragActive ? (
            <p className="text-primary-600 font-medium">Drop the PDF files here...</p>
          ) : (
            <>
              <p className="text-slate-600 font-medium mb-1">
                Drag & drop PDF files here, or click to select
              </p>
              <p className="text-sm text-slate-400">Maximum 5 files at once</p>
            </>
          )}
        </div>
        
        {/* Options */}
        <div className="mt-4 flex items-center">
          <label className="flex items-center cursor-pointer">
            <input
              type="checkbox"
              checked={isPublic}
              onChange={(e) => setIsPublic(e.target.checked)}
              className="w-4 h-4 text-primary-600 border-slate-300 rounded focus:ring-primary-500"
            />
            <span className="ml-2 text-sm text-slate-600">Make public (accessible by all users)</span>
          </label>
        </div>
        
        {uploadMutation.isPending && (
          <div className="mt-4 flex items-center text-primary-600">
            <LoadingSpinner size="sm" />
            <span className="ml-2 text-sm">Uploading...</span>
          </div>
        )}
      </div>
      
      {/* PDF List */}
      <div className="card">
        <h2 className="text-lg font-semibold text-slate-800 mb-4">Your Documents</h2>
        
        {loadingPdfs ? (
          <div className="py-8">
            <LoadingSpinner />
          </div>
        ) : pdfData?.pdfs?.length === 0 ? (
          <div className="py-8 text-center text-slate-500">
            <DocumentTextIcon className="w-12 h-12 mx-auto mb-2 text-slate-300" />
            <p>No documents uploaded yet</p>
          </div>
        ) : (
          <div className="space-y-3">
            {pdfData?.pdfs?.map((pdf) => (
              <div 
                key={pdf.id}
                className="flex items-center justify-between p-4 bg-slate-50 rounded-lg"
              >
                <div className="flex items-center min-w-0 flex-1">
                  <DocumentTextIcon className="w-8 h-8 text-red-500 flex-shrink-0" />
                  <div className="ml-3 min-w-0">
                    <p className="text-sm font-medium text-slate-800 truncate">
                      {pdf.original_filename}
                    </p>
                    <div className="flex items-center gap-3 text-xs text-slate-500">
                      <span>{formatFileSize(pdf.file_size)}</span>
                      <span>{format(new Date(pdf.created_at), 'MMM d, yyyy')}</span>
                      {pdf.is_public && (
                        <span className="badge-info">Public</span>
                      )}
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center gap-2 ml-4">
                  {/* Status badge */}
                  {pdf.is_ingested ? (
                    <span className="badge-success flex items-center">
                      <CheckCircleIcon className="w-3 h-3 mr-1" />
                      Ingested
                    </span>
                  ) : (
                    <span className="badge-warning flex items-center">
                      <XCircleIcon className="w-3 h-3 mr-1" />
                      Not Ingested
                    </span>
                  )}
                  
                  {/* Ingest button */}
                  {!pdf.is_ingested && (
                    <button
                      onClick={() => ingestMutation.mutate(pdf.id)}
                      disabled={ingestMutation.isPending}
                      className="btn-secondary text-xs py-1 px-3"
                    >
                      {ingestMutation.isPending ? (
                        <LoadingSpinner size="sm" />
                      ) : (
                        <>
                          <ArrowPathIcon className="w-3 h-3 inline mr-1" />
                          Ingest
                        </>
                      )}
                    </button>
                  )}
                  
                  {/* Delete button */}
                  <button
                    onClick={() => {
                      if (confirm('Are you sure you want to delete this PDF?')) {
                        deleteMutation.mutate(pdf.id)
                      }
                    }}
                    disabled={deleteMutation.isPending}
                    className="p-2 text-slate-400 hover:text-red-500 transition-colors"
                  >
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
