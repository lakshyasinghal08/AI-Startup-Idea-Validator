/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      colors: {
        background: '#f8fafc',
        surface: '#ffffff',
        primary: {
          DEFAULT: '#2563eb',
          hover: '#1d4ed8',
          soft: '#eff6ff',
          ink: '#0f172a',
        },
        success: {
          DEFAULT: '#059669',
          soft: '#ecfdf5',
          border: '#a7f3d0',
          ink: '#065f46',
        },
        warning: {
          DEFAULT: '#d97706',
          soft: '#fffbeb',
          border: '#fde68a',
          ink: '#92400e',
        },
        danger: {
          DEFAULT: '#dc2626',
          soft: '#fef2f2',
          border: '#fecaca',
          ink: '#991b1b',
        },
        muted: {
          DEFAULT: '#64748b',
          soft: '#f1f5f9',
          border: '#e2e8f0',
        },
      },
    },
  },
  plugins: [],
};
