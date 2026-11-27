import React from 'react';
import clsx from 'clsx';
import { AlertCircle, CheckCircle, Info, XCircle } from 'lucide-react';

interface AlertProps {
  type: 'success' | 'error' | 'info' | 'warning';
  title?: string;
  message: string;
  onClose?: () => void;
  className?: string;
}

const configs = {
  success: { bg: 'bg-green-50 border-green-200', text: 'text-green-800', Icon: CheckCircle, iconColor: 'text-green-500' },
  error: { bg: 'bg-red-50 border-red-200', text: 'text-red-800', Icon: XCircle, iconColor: 'text-red-500' },
  info: { bg: 'bg-blue-50 border-blue-200', text: 'text-blue-800', Icon: Info, iconColor: 'text-blue-500' },
  warning: { bg: 'bg-yellow-50 border-yellow-200', text: 'text-yellow-800', Icon: AlertCircle, iconColor: 'text-yellow-500' },
};

export function Alert({ type, title, message, onClose, className }: AlertProps) {
  const { bg, text, Icon, iconColor } = configs[type];
  return (
    <div className={clsx('flex gap-3 p-4 rounded-lg border', bg, className)}>
      <Icon className={clsx('h-5 w-5 mt-0.5 flex-shrink-0', iconColor)} />
      <div className="flex-1 min-w-0">
        {title && <p className={clsx('font-semibold text-sm', text)}>{title}</p>}
        <p className={clsx('text-sm', text)}>{message}</p>
      </div>
      {onClose && (
        <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
          <XCircle className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
