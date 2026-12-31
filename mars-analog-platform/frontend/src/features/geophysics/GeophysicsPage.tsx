import { AlertTriangle, ExternalLink, Loader2 } from 'lucide-react'
import { Card } from '../../components/ui/Card'
import { PageHeader } from '../../components/ui/PageHeader'
import { useGeophysicalSources } from '../../lib/api/hooks'
import type { GeophysicalSource } from '../../lib/api/types'

function SourceCard({ source }: { source: GeophysicalSource }) {
  return (
    <Card className="p-5 space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <span className="text-[9px] uppercase tracking-widest font-bold text-[#2563EB]">
            {source.planet} · {source.modality} field
          </span>
          <h2 className="mt-1 text-sm font-black uppercase">{source.dataset}</h2>
        </div>
        <span className="shrink-0 border border-[#0D0D0D] bg-[#FEF9C3] px-2 py-1 text-[9px] uppercase tracking-wide font-bold">
          Archive only
        </span>
      </div>
      <dl className="grid gap-3 text-xs sm:grid-cols-2">
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Instrument</dt>
          <dd className="mt-1 font-bold">{source.instrument}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Product</dt>
          <dd className="mt-1">{source.data_product}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Measured parameters</dt>
          <dd className="mt-1">{source.measured_parameters.join(', ')}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Units</dt>
          <dd className="mt-1">{source.units.join(', ')}</dd>
        </div>
      </dl>
      <p className="text-xs leading-relaxed text-[#4B5563]">{source.comparison_note}</p>
      <a
        href={source.archive_url}
        target="_blank"
        rel="noreferrer"
        className="inline-flex items-center gap-1 text-xs font-bold text-[#2563EB] hover:underline"
      >
        Open public archive <ExternalLink size={12} />
      </a>
    </Card>
  )
}

export default function GeophysicsPage() {
  const { data: sources, isLoading, isError } = useGeophysicalSources()

  return (
    <div className="max-w-6xl mx-auto space-y-6 font-mono">
      <PageHeader
        eyebrow="ENVIRONMENTAL CONTEXT"
        title="Electromagnetic & Electric Fields"
        subtitle="Measured field products are listed separately from the terrain analog score. No field values are inferred from terrain."
      />

      <Card className="flex items-start gap-3 p-4 bg-[#FEF9C3]">
        <AlertTriangle size={18} className="mt-0.5 shrink-0 text-[#854D0E]" />
        <div className="text-xs leading-relaxed">
          <strong className="uppercase">No field observations are loaded locally.</strong>{' '}
          These links identify public archives; the dashboard does not report comparison values until
          measured products have been ingested and harmonized. Magnetic measurements are not surface
          susceptibility, and electric-field wave spectra are not electrostatic potential. None of
          these fields affect the existing 10-feature terrain score.
        </div>
      </Card>

      {isLoading && (
        <div className="flex items-center gap-2 text-xs font-bold uppercase">
          <Loader2 className="animate-spin" size={16} /> Loading dataset sources
        </div>
      )}
      {isError && (
        <Card className="p-5 text-sm text-[#B91C1C]">
          Could not load the geophysical source catalogue.
        </Card>
      )}
      {sources && (
        <div className="grid gap-4 lg:grid-cols-2">
          {sources.map((source) => <SourceCard key={source.source_id} source={source} />)}
        </div>
      )}
    </div>
  )
}
