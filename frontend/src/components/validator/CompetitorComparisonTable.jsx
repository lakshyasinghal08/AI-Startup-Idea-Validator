import React from 'react';

export const CompetitorComparisonTable = React.memo(({ competitors }) => {
  if (!Array.isArray(competitors) || competitors.length === 0) {
    return null;
  }

  return (
    <div className="space-y-3 pt-2">
      <div className="flex items-center justify-between gap-2">
        <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
          Competitor Comparison Matrix
        </h4>
        <span className="text-[11px] text-slate-400">Grounded in live Tavily sources</span>
      </div>

      <div className="overflow-x-auto print:overflow-visible border border-slate-200 rounded-xl bg-white">
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs sm:text-sm">
          <thead className="bg-slate-50 text-slate-600 font-semibold uppercase text-[11px] tracking-wider">
            <tr>
              <th scope="col" className="px-4 py-3 whitespace-nowrap">
                Competitor
              </th>
              <th scope="col" className="px-4 py-3 whitespace-nowrap">
                Pricing
              </th>
              <th scope="col" className="px-4 py-3 min-w-[200px]">
                Strengths
              </th>
              <th scope="col" className="px-4 py-3 min-w-[200px]">
                Weaknesses
              </th>
              <th scope="col" className="px-4 py-3 whitespace-nowrap">
                Market Position
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200/80 text-slate-700">
            {competitors.map((comp, idx) => {
              const isObj = typeof comp === 'object' && comp !== null;
              const name = isObj ? comp.name : String(comp);
              const pricing = isObj && comp.pricing ? comp.pricing : 'Not available from current search results.';
              const position = isObj && comp.market_position ? comp.market_position : 'Market Player';
              const strengthsList = isObj && Array.isArray(comp.strengths) ? comp.strengths : [];
              const weaknessesList =
                isObj && Array.isArray(comp.weaknesses)
                  ? comp.weaknesses
                  : comp?.vulnerability
                  ? [comp.vulnerability]
                  : [];

              return (
                <tr key={idx} className="hover:bg-slate-50/70 transition align-top">
                  <td className="px-4 py-3.5 font-semibold text-slate-900 whitespace-nowrap">
                    {name}
                  </td>
                  <td className="px-4 py-3.5 text-slate-600 text-xs max-w-[180px]">
                    {pricing}
                  </td>
                  <td className="px-4 py-3.5 text-xs text-emerald-900 align-top">
                    {strengthsList.length > 0 ? (
                      <ul className="list-disc pl-4 space-y-1">
                        {strengthsList.map((s, sIdx) => (
                          <li key={sIdx}>{s}</li>
                        ))}
                      </ul>
                    ) : (
                      <span className="text-slate-400">Not listed</span>
                    )}
                  </td>
                  <td className="px-4 py-3.5 text-xs text-amber-900 align-top">
                    {weaknessesList.length > 0 ? (
                      <ul className="list-disc pl-4 space-y-1">
                        {weaknessesList.map((w, wIdx) => (
                          <li key={wIdx}>{w}</li>
                        ))}
                      </ul>
                    ) : (
                      <span className="text-slate-400">Not listed</span>
                    )}
                  </td>
                  <td className="px-4 py-3.5">
                    <span className="inline-flex items-center text-[11px] font-medium bg-blue-50 text-blue-700 px-2.5 py-0.5 rounded-full border border-blue-100 whitespace-nowrap">
                      {position}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
});

CompetitorComparisonTable.displayName = 'CompetitorComparisonTable';

export default CompetitorComparisonTable;
