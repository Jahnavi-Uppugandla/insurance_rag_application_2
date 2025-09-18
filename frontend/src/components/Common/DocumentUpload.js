import React, { useState } from 'react';
import axios from 'axios';

function DocumentUpload({ onUploadSuccess }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');
  const [error, setError] = useState('');

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {                     
      const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
      if (allowedTypes.includes(file.type)) {
        setSelectedFile(file); 
        setError('');
      } else {
        setError('Please select a PDF or DOCX file');
        setSelectedFile(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setIsUploading(true);
    setUploadStatus('Uploading document...');
    setError('');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const token = localStorage.getItem('token');
      const response = await axios.post('/api/search/ingest', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          'Authorization': 'Bearer ' + token
        }
      });

      setUploadStatus('Document uploaded and processed successfully!');
      setSelectedFile(null);
      if (onUploadSuccess) onUploadSuccess();
      
      // Clear success message after 3 seconds
      setTimeout(() => setUploadStatus(''), 3000);
    } catch (error) {
      setError(error.response?.data?.error || 'Upload failed');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div style={{ padding: '20px', border: '1px solid #dee2e6', borderRadius: '8px', backgroundColor: '#f8f9fa' }}>
      <h3>Upload Insurance Documents</h3>
      <p>Upload PDF or DOCX files containing insurance policies, procedures, or guidelines.</p>
      
      <div style={{ marginBottom: '15px' }}>
        <input
          type="file"
          accept=".pdf,.docx"
          onChange={handleFileSelect}
          disabled={isUploading}
          style={{ marginBottom: '10px' }}
        />
        
        {selectedFile && (
          <div style={{ fontSize: '14px', color: '#6c757d' }}>
            Selected: {selectedFile.name} ({Math.round(selectedFile.size / 1024)} KB)
          </div>
        )}
      </div>

      <button
        onClick={handleUpload}
        disabled={!selectedFile || isUploading}
        style={{
          padding: '10px 20px',
          backgroundColor: selectedFile && !isUploading ? '#28a745' : '#6c757d',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: selectedFile && !isUploading ? 'pointer' : 'not-allowed'
        }}
      >
        {isUploading ? 'Processing...' : 'Upload Document'}
      </button>

      {uploadStatus && (
        <div style={{ color: '#28a745', marginTop: '10px', fontSize: '14px' }}>
          {uploadStatus}
        </div>
      )}

      {error && (
        <div style={{ color: '#dc3545', marginTop: '10px', fontSize: '14px' }}>
          {error}
        </div>
      )}
    </div>
  );
}

export default DocumentUpload;
