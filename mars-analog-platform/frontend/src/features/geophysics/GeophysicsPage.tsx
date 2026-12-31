import {
  AlertTriangle,
  ExternalLink,
  Loader2,
} from 'lucide-react'
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Card } from '../../components/ui/Card'
import { PageHeader } from '../../components/ui/PageHeader'
import { useGeophysicalMeasurements, useGeophysicalSources } from '../../lib/api/hooks'
import type { GeophysicalMeasurement, GeophysicalSource } from '../../lib/api/types'

function SourceCard({ source }: { source: GeophysicalSource }) {
  return (
    <Card className="p-5 space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <span className="text-[9px] uppercase tracking-widest font-bold text-[#2563EB]">
            {source.planet} · {source.modality} measurements
          </span>
          <h2 className="mt-1 text-sm font-black uppercase">{source.dataset}</h2>
        </div>
        <span className={`shrink-0 border border-[#0D0D0D] px-2 py-1 text-[9px] uppercase tracking-wide font-bold ${
          source.data_status === 'sample_loaded' ? 'bg-[#DCFCE7]' : 'bg-[#FEF9C3]'
        }`}>
          {source.data_status === 'sample_loaded' ? 'Sample loaded' : 'Archive only'}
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

function MeasurementCard({ measurement }: { measurement: GeophysicalMeasurement }) {
  const color = measurement.modality === 'magnetic' ? '#C11720' : '#2563EB'

  return (
    <Card className="space-y-5 p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <span className="text-[9px] uppercase tracking-widest font-bold text-[#6B7280]">
            {measurement.planet === 'Earth' ? 'MMS-1' : 'MAVEN'} · {measurement.modality} · {measurement.interval_start.slice(0, 10)} UTC
          </span>
          <h2 className="mt-1 text-sm font-black uppercase">
            {measurement.measurement} <span className="normal-case">({measurement.units})</span>
          </h2>
        </div>
        <span className="border border-[#0D0D0D] bg-[#E0E7FF] px-2 py-1 text-[9px] uppercase tracking-wide font-bold">
          {measurement.measurement_basis === 'derived_attribute'
            ? 'Derived attribute'
            : 'Direct instrument variable'}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
        {[
          ['Mean', measurement.summary.mean],
          ['Median', measurement.summary.median],
          ['Minimum', measurement.summary.minimum],
          ['Maximum', measurement.summary.maximum],
        ].map(([label, value]) => (
          <div key={label} className="border border-[#E5E7EB] p-3">
            <div className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">{label}</div>
            <div className="mt-1 font-black">{Number(value).toFixed(2)} {measurement.units}</div>
          </div>
        ))}
      </div>

      <div className="h-56 w-full" role="img" aria-label={`${measurement.measurement} hourly means`}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={measurement.hourly_averages} margin={{ top: 8, right: 12, bottom: 0, left: 4 }}>
            <CartesianGrid stroke="#E5E7EB" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="hour_utc" interval={3} tick={{ fontSize: 9 }} />
            <YAxis width={64} tick={{ fontSize: 9 }} />
            <Tooltip
              labelFormatter={(label) => `${label} UTC`}
              formatter={(value) => [`${Number(value).toFixed(3)} ${measurement.units}`, 'Hourly mean']}
            />
            <Line
              type="monotone"
              dataKey="value"
              name="Hourly mean"
              stroke={color}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <dl className="grid gap-3 border-t border-[#E5E7EB] pt-4 text-xs sm:grid-cols-2">
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Retained records</dt>
          <dd className="mt-1 font-bold">{measurement.sample_count.toLocaleString()}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Coordinate frame</dt>
          <dd className="mt-1 font-bold">{measurement.coordinate_frame ?? 'Not applicable'}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Source parameters</dt>
          <dd className="mt-1">{measurement.source_parameters.join(', ')}</dd>
        </div>
        <div>
          <dt className="text-[9px] uppercase tracking-widest text-[#6B7280] font-bold">Quality handling</dt>
          <dd className="mt-1">{measurement.quality_filter}</dd>
        </div>
      </dl>

      <p className="text-xs leading-relaxed text-[#4B5563]">{measurement.derivation}</p>
      <p className="text-xs leading-relaxed text-[#4B5563]">{measurement.interpretation_note}</p>
      <div className="flex flex-wrap items-center justify-between gap-2 text-[10px] text-[#6B7280]">
        <span className="break-all">
          {measurement.product_file} · {measurement.checksum_algorithm} ({measurement.checksum_origin}): {measurement.source_checksum}
        </span>
        <span>{measurement.aggregation}</span>
        <a
          href={measurement.product_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1 font-bold text-[#2563EB] hover:underline"
        >
          View source product <ExternalLink size={11} />
        </a>
      </div>
    </Card>
  )
}

function MagneticChart({ rows }: { rows: GeophysicalMeasurement[] }) {
  const earth = rows.find(r => r.source_id === 'earth_mms_fields')
  const mars = rows.find(r => r.source_id === 'mars_maven_mag')
  if (!earth || !mars || earth.units !== 'nT' || mars.units !== 'nT') return null
  const date = earth.interval_start.slice(0, 10)
  if (date !== mars.interval_start.slice(0, 10)) return null
  const series = Array.from({ length: 24 }, (_, i) => {
    const hour = String(i).padStart(2, '0') + ':00'
    const mean = (r: GeophysicalMeasurement) => r.hourly_averages.find(p => p.hour_utc === hour)?.value ?? null
    return { hour, Earth: mean(earth), Mars: mean(mars) }
  })
  return (
    <Card className="p-4">
      <h2 className="font-bold">Hourly magnetic magnitude · nT · {date} UTC</h2>
      <p className="text-xs my-2"><span className="text-blue-700">Earth (MMS-1)</span> / <span className="text-red-700">Mars (MAVEN)</span> · logarithmic scale</p>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={series}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="hour" interval={3} tick={{ fontSize: 10 }} />
          <YAxis scale="log" domain={['auto', 'auto']} tick={{ fontSize: 10 }} />
          <Tooltip />
          <Line dataKey="Earth" stroke="#1d4ed8" strokeWidth={2} />
          <Line dataKey="Mars" stroke="#b91c1c" strokeDasharray="6 3" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  )
}

export default function GeophysicsPage() {
  const { data: sources, isLoading, isError } = useGeophysicalSources()
  const {
    data: measurements,
    isLoading: measurementsLoading,
    isError: measurementsError,
  } = useGeophysicalMeasurements()

  return (
    <div className="max-w-6xl mx-auto space-y-6 font-mono">
      <PageHeader
        eyebrow="ENVIRONMENTAL CONTEXT"
        title="Electromagnetic & Electric Fields"
        subtitle="Source measurements and clearly labeled derived attributes are shown separately from the 10-feature terrain score."
      />

      <Card className="flex items-start gap-3 p-4 bg-[#FEF9C3]">
        <AlertTriangle size={18} className="mt-0.5 shrink-0 text-[#854D0E]" />
        <div className="text-xs leading-relaxed">
          These spacecraft sampled different orbits and plasma conditions. Hourly means reflect each
          instrument’s sampling rate. They do not measure surface fields or affect terrain scores.
          MAVEN spacecraft potential has no equivalent Earth sample here.
        </div>
      </Card>

      {(isLoading || measurementsLoading) && (
        <div className="flex items-center gap-2 text-xs font-bold uppercase">
          <Loader2 className="animate-spin" size={16} /> Loading field data
        </div>
      )}
      {isError && (
        <Card className="p-5 text-sm text-[#B91C1C]">
          Could not load the geophysical source catalogue.
        </Card>
      )}
      {measurementsError && (
        <Card className="p-5 text-sm text-[#B91C1C]">
          Could not load the validated measurement summaries.
        </Card>
      )}
      {measurements && measurements.length > 0 && (
        <div className="space-y-4">
          <MagneticChart rows={measurements} />
          {measurements.map((measurement) => (
            <MeasurementCard key={measurement.measurement_id} measurement={measurement} />
          ))}
        </div>
      )}
      {sources && (
        <div className="grid gap-4 lg:grid-cols-2">
          {sources.map((source) => <SourceCard key={source.source_id} source={source} />)}
        </div>
      )}
    </div>
  )
}
