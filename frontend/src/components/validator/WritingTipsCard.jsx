import React from 'react';
import { CheckCircle2, Lightbulb } from 'lucide-react';
import Card from '@/components/common/Card';

const WRITING_TIPS = [
  {
    title: 'Target Audience',
    description:
      'Specify who experiences the problem (e.g., college seniors, regional logistics fleets, indie clinics).',
  },
  {
    title: 'Core Pain Point',
    description: 'Explain why existing tools or manual workflows fall short today.',
  },
  {
    title: 'Product Mechanism',
    description:
      'Mention how your product solves it (e.g., AI mock voice coaching, automated route scoring).',
  },
  {
    title: 'Business Model',
    description:
      'Include how you plan to monetize (freemium B2C, per-seat B2B SaaS, or institutional licensing).',
  },
];

export const WritingTipsCard = React.memo(({ compact = false }) => {
  return (
    <Card
      title="Tips for Writing a Strong Startup Idea"
      subtitle="Include these four dimensions for sharper TAM sizing, competitor discovery, and scoring"
      icon={Lightbulb}
      iconClassName="text-amber-600 bg-amber-50 border-amber-100"
      contentClassName={compact ? 'p-5' : 'p-6'}
    >
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {WRITING_TIPS.map((tip) => (
          <div
            key={tip.title}
            className="bg-slate-50/70 border border-slate-200/80 rounded-xl p-4 flex items-start gap-3"
          >
            <CheckCircle2
              className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5"
              aria-hidden="true"
            />
            <div className="space-y-1">
              <h4 className="text-sm font-semibold text-slate-900">{tip.title}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{tip.description}</p>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
});

WritingTipsCard.displayName = 'WritingTipsCard';

export default WritingTipsCard;
