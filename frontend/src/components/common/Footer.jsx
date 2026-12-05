import React from 'react';
import { Link } from 'react-router-dom';

export const Footer = () => {
  return (
    <footer className="mt-auto border-t border-slate-200/80 bg-white py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
        <div className="text-center sm:text-left space-y-1">
          <p className="font-semibold text-slate-800 text-sm">
            AI Startup Idea Validator
          </p>
          <p>
            Infosys Springboard Virtual Internship 7.0 &bull; Powered by FastAPI, Groq LPU & Tavily Search
          </p>
        </div>

        <div className="flex items-center gap-5">
          <Link to="/" className="hover:text-slate-900 transition">
            Home
          </Link>
          <Link to="/validator" className="hover:text-slate-900 transition">
            Validator
          </Link>
          <Link to="/about" className="hover:text-slate-900 transition">
            Architecture
          </Link>
          <a
            href="https://github.com/lakshyasinghal08/AI-Startup-Idea-Validator"
            target="_blank"
            rel="noopener noreferrer"
            className="text-blue-600 hover:text-blue-700 font-medium hover:underline transition"
          >
            GitHub
          </a>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
