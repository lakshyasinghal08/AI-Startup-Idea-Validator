import React from 'react';

export const Card = ({
  id,
  children,
  title,
  subtitle,
  icon: Icon,
  iconClassName = 'text-blue-600 bg-blue-50 border-blue-100',
  className = '',
  contentClassName = 'p-6',
  headerAction,
}) => {
  return (
    <section
      id={id}
      className={`bg-white rounded-xl border border-slate-200/90 shadow-sm transition-shadow ${className}`}
    >
      {(title || subtitle || headerAction || Icon) && (
        <div className="px-5 sm:px-6 py-4 border-b border-slate-100 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-[200px] flex-1">
            {Icon && (
              <div
                className={`w-9 h-9 rounded-lg border flex items-center justify-center flex-shrink-0 ${iconClassName}`}
                aria-hidden="true"
              >
                <Icon className="w-4 h-4" />
              </div>
            )}
            <div className="min-w-0">
              {title && (
                <h3 className="font-semibold text-slate-900 text-base tracking-tight break-words">
                  {title}
                </h3>
              )}
              {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
            </div>
          </div>
          {headerAction && <div className="flex-shrink-0">{headerAction}</div>}
        </div>
      )}
      <div className={contentClassName}>{children}</div>
    </section>
  );
};

export default Card;
