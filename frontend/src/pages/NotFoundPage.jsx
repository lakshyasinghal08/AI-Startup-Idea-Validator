import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import Button from '@/components/common/Button';

export const NotFoundPage = () => {
  return (
    <div className="text-center py-24 px-4 space-y-5 max-w-md mx-auto">
      <div className="inline-flex items-center justify-center px-4 py-1.5 rounded-full bg-slate-100 text-slate-700 text-sm font-bold tracking-wider">
        404 &bull; NOT FOUND
      </div>
      <div className="space-y-2">
        <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight">Page Not Found</h1>
        <p className="text-sm text-slate-600 leading-relaxed">
          The page you are looking for does not exist or may have been moved.
        </p>
      </div>
      <div className="pt-2 flex justify-center gap-3">
        <Link to="/">
          <Button variant="primary">
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />
            <span>Return Home</span>
          </Button>
        </Link>
        <Link to="/validator">
          <Button variant="secondary">Open Validator</Button>
        </Link>
      </div>
    </div>
  );
};

export default NotFoundPage;
