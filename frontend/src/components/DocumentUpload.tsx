import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File } from 'lucide-react';

interface DocumentUploadProps {
  onUpload: (file: File) => void;
  disabled?: boolean;
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ onUpload, disabled }) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      onUpload(acceptedFiles[0]);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    disabled,
  });

  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-xl p-8 text-center cursor-pointer
        transition-colors duration-200
        ${isDragActive 
          ? 'border-primary-500 bg-primary-50' 
          : 'border-gray-300 hover:border-primary-400'
        }
        ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
      `}
    >
      <input {...getInputProps()} />
      <div className="flex flex-col items-center space-y-4">
        {isDragActive ? (
          <Upload className="w-12 h-12 text-primary-500 animate-bounce" />
        ) : (
          <File className="w-12 h-12 text-gray-400" />
        )}
        <div>
          <p className="text-lg font-medium text-gray-700">
            {isDragActive 
              ? 'Déposez le fichier ici...' 
              : 'Glissez-déposez un document ici'}
          </p>
          <p className="text-sm text-gray-500 mt-1">
            ou cliquez pour sélectionner
          </p>
        </div>
        <p className="text-xs text-gray-400">
          PDF, DOCX, TXT • Max 10 MB
        </p>
      </div>
    </div>
  );
};

export default DocumentUpload;
