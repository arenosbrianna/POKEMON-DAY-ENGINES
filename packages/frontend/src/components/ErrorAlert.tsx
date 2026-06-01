import React from 'react';
import { AlertCircle, X } from 'lucide-react';

interface ErrorAlertProps {
  message: string;
  onDismiss?: () => void;
}

export default function ErrorAlert({ message, onDismiss }: ErrorAlertProps) {
  return (
    <div className="bg-red-900 border border-red-700 rounded-lg p-4 mb-4 flex items-start gap-3">
      <AlertCircle className="text-red-300 flex-shrink-0 mt-0.5" size={20} />
      <div className="flex-1">
        <p className="text-red-100">{message}</p>
      </div>
      {onDismiss && (
        <button onClick={onDismiss} className="text-red-300 hover:text-red-200">
          <X size={20} />
        </button>
      )}
    </div>
  );
}
