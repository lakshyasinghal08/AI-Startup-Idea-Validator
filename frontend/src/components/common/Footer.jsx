import React from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Sparkles } from 'lucide-react';
import { APP_NAME } from '@/utils/constants';

export const Footer = () => {
  return (
    <footer className="mt-auto border-t border-slate-200/80 bg-white py-8 no-print">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 text-xs text-slate-500">
        <div className="space-y-1.5">
          <div className="flex items-center gap-2 text-slate-900 font-semibold text-sm">
            <Sparkles className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
            <span>{APP_NAME}</span>
          </div>
          <p className="text-slate-500 max-w-md leading-relaxed">
            Evidence-grounded venture evaluation combining live web intelligence, competitor benchmarking, strategic risk audits, and launch roadmaps.
          </p>
        </div>

        <nav aria-label="Footer Navigation" className="flex flex-wrap items-center gap-x-6 gap-y-2">
          <Link to="/" className="hover:text-slate-900 transition">
            Overview
          </Link>
          <Link to="/validator" className="hover:text-slate-900 transition">
            Workspace
          </Link>
          <Link to="/about" className="hover:text-slate-900 transition">
            Methodology &amp; Stack
          </Link>
          <a
            href="https://ai-startup-idea-validator-rlfz.onrender.com/docs"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 hover:text-slate-900 transition"
          >
            <span>API Docs</span>
            <ExternalLink className="w-3 h-3" aria-hidden="true" />
          </a>
          <a
            href="https://github.com/lakshyasinghal08/AI-Startup-Idea-Validator"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-primary hover:underline font-medium transition"
          >
            <span>GitHub</span>
            <ExternalLink className="w-3 h-3" aria-hidden="true" />
          </a>
        </nav>
      </div>
    </footer>
  );
};

export default Footer;
