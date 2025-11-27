'use client'

import { Fragment, useMemo } from 'react'
import { Dialog, Transition } from '@headlessui/react'
import { Loader2, X, Brain, BarChart2, Layers, Timer, ArrowUpRight } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { signalsApi } from '@/lib/api'
import { Signal } from '@/types'

interface SignalDetailModalProps {
  open: boolean
  onClose: () => void
  signalId: string | null
  previewSignal: Signal | null
}

export function SignalDetailModal({ open, onClose, signalId, previewSignal }: SignalDetailModalProps) {
  const { data, isFetching } = useQuery({
    queryKey: ['signal', signalId],
    queryFn: () => (signalId ? signalsApi.getSignal(signalId) : null),
    enabled: open && !!signalId,
    refetchOnWindowFocus: false,
  })

  const signal = data ?? previewSignal

  const featureEntries = useMemo(() => {
    if (!signal?.features) return []
    return Object.entries(signal.features)
      .filter(([_, value]) => value !== null && value !== undefined)
      .sort((a, b) => Math.abs((b[1] as number) ?? 0) - Math.abs((a[1] as number) ?? 0))
      .slice(0, 8) as Array<[string, number]>
  }, [signal])

  const modelDrivers = useMemo(() => {
    const snapshot = signal?.model_metadata?.feature_snapshot
    if (!snapshot) return []
    return Object.entries(snapshot)
      .filter(([_, value]) => value !== null && value !== undefined)
      .sort((a, b) => Math.abs((b[1] as number) ?? 0) - Math.abs((a[1] as number) ?? 0))
      .slice(0, 8) as Array<[string, number]>
  }, [signal])

  const missingFeatures = signal?.model_metadata?.missing_features ?? []

  return (
    <Transition appear show={open} as={Fragment}>
      <Dialog as="div" className="relative z-50" onClose={onClose}>
        <Transition.Child
          as={Fragment}
          enter="ease-out duration-200"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-150"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-black/30" />
        </Transition.Child>

        <div className="fixed inset-0 overflow-y-auto">
          <div className="flex min-h-full items-center justify-center p-4 text-center">
            <Transition.Child
              as={Fragment}
              enter="ease-out duration-200"
              enterFrom="opacity-0 scale-95"
              enterTo="opacity-100 scale-100"
              leave="ease-in duration-150"
              leaveFrom="opacity-100 scale-100"
              leaveTo="opacity-0 scale-95"
            >
              <Dialog.Panel className="w-full max-w-4xl transform overflow-hidden rounded-2xl bg-white p-6 text-left align-middle shadow-xl transition-all">
                <div className="flex items-start justify-between mb-6">
                  <div>
                    <Dialog.Title as="h3" className="text-2xl font-semibold text-gray-900">
                      {signal?.symbol ?? 'Loading signal...'}
                    </Dialog.Title>
                    <p className="text-sm text-gray-500">
                      Generated {signal ? new Date(signal.created_at).toLocaleString() : '—'}
                    </p>
                  </div>
                  <button
                    onClick={onClose}
                    className="rounded-full p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100"
                  >
                    <X className="h-5 w-5" />
                  </button>
                </div>

                {isFetching && (
                  <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Updating signal details...
                  </div>
                )}

                {signal ? (
                  <div className="space-y-6">
                    <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <MetricCard label="Signal Type" value={signal.signal_type} accent={signal.signal_type === 'BUY' ? 'text-green-600' : 'text-red-600'} />
                      <MetricCard label="Confidence" value={`${signal.confidence.toFixed(1)}%`} />
                      <MetricCard
                        label="Win Probability"
                        value={
                          signal.win_probability !== null && signal.win_probability !== undefined
                            ? `${(signal.win_probability * 100).toFixed(1)}%`
                            : '—'
                        }
                        icon={Brain}
                      />
                      <MetricCard
                        label="Kelly Fraction"
                        value={
                          signal.kelly_fraction !== null && signal.kelly_fraction !== undefined
                            ? `${(signal.kelly_fraction * 100).toFixed(1)}%`
                            : '—'
                        }
                      />
                    </section>

                    <section className="grid grid-cols-1 md:grid-cols-3 gap-4 bg-gray-50 border rounded-xl p-4">
                      <div>
                        <h4 className="text-sm font-semibold text-gray-700 mb-2">Execution Plan</h4>
                        <ul className="space-y-2 text-sm text-gray-600">
                          {signal.entry_price && (
                            <li>
                              <span className="font-medium text-gray-800">Entry:</span> ${signal.entry_price.toLocaleString()}
                            </li>
                          )}
                          {signal.stop_loss && (
                            <li className="text-red-600">
                              <span className="font-medium text-red-700">Stop Loss:</span> ${signal.stop_loss.toLocaleString()}
                            </li>
                          )}
                          {signal.take_profit?.map((target, idx) => (
                            <li key={idx} className="text-green-600 flex items-center gap-1">
                              <ArrowUpRight className="h-3 w-3" />
                              <span className="font-medium text-green-700">TP{idx + 1}:</span> ${target.price.toLocaleString()} ({target.percentage}%)
                            </li>
                          ))}
                          {signal.profit_ratio && (
                            <li>
                              <span className="font-medium text-gray-800">Reward/Risk:</span> {signal.profit_ratio.toFixed(2)}x
                            </li>
                          )}
                        </ul>
                      </div>
                      <div className="md:col-span-2">
                        <h4 className="text-sm font-semibold text-gray-700 mb-2">Rationale</h4>
                        <p className="text-sm text-gray-600 leading-relaxed">
                          {signal.reasoning ?? 'No extended reasoning provided for this signal.'}
                        </p>
                      </div>
                    </section>

                    <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <Card title="Model Drivers" icon={Brain}>
                        {modelDrivers.length > 0 ? (
                          <div className="space-y-2">
                            {modelDrivers.map(([key, value]) => (
                              <div key={key} className="flex items-center justify-between text-sm text-gray-600">
                                <span className="font-medium text-gray-700 capitalize">{formatKey(key)}</span>
                                <span>{value.toFixed(3)}</span>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <EmptyState message="Model feature contributions not available." />
                        )}
                      </Card>

                      <Card title="Indicator Snapshot" icon={BarChart2}>
                        {signal.indicators ? (
                          <div className="grid grid-cols-2 gap-3 text-sm">
                            {Object.entries(signal.indicators)
                              .slice(0, 8)
                              .map(([key, value]) => (
                                <div key={key} className="space-y-1">
                                  <div className="text-xs uppercase tracking-wide text-gray-500">{formatKey(key)}</div>
                                  <div className="text-gray-800 font-medium">
                                    {typeof value === 'number'
                                      ? value.toFixed(3)
                                      : typeof value === 'object' && value !== null && 'current_price' in value
                                      ? (value as any).current_price?.toFixed?.(3) ?? JSON.stringify(value)
                                      : JSON.stringify(value)}
                                  </div>
                                </div>
                              ))}
                          </div>
                        ) : (
                          <EmptyState message="No indicator data captured for this signal." />
                        )}
                      </Card>
                    </section>

                    <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <Card title="Engineered Features" icon={Layers}>
                        {featureEntries.length > 0 ? (
                          <div className="space-y-2">
                            {featureEntries.map(([key, value]) => (
                              <div key={key} className="flex items-center justify-between text-sm text-gray-600">
                                <span className="font-medium text-gray-700 capitalize">{formatKey(key)}</span>
                                <span>{value.toFixed(4)}</span>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <EmptyState message="Feature vector not stored for this signal." />
                        )}
                      </Card>

                      <Card title="Model Metrics" icon={Timer}>
                        {signal.model_metadata?.model_metrics && Object.keys(signal.model_metadata.model_metrics).length > 0 ? (
                          <div className="space-y-2 text-sm text-gray-600">
                            {Object.entries(signal.model_metadata.model_metrics).map(([key, value]) => (
                              <div key={key} className="flex items-center justify-between">
                                <span className="font-medium text-gray-700 capitalize">{formatKey(key)}</span>
                                <span>{value?.toFixed ? value.toFixed(3) : value ?? '—'}</span>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <EmptyState message="No walk-forward metrics reported for this model run." />
                        )}

                        {missingFeatures.length > 0 && (
                          <div className="mt-4">
                            <div className="text-xs uppercase tracking-wide text-gray-500 mb-1">Missing Features</div>
                            <div className="flex flex-wrap gap-2">
                              {missingFeatures.map((feature) => (
                                <span key={feature} className="px-2 py-1 bg-yellow-100 text-yellow-700 rounded text-xs capitalize">
                                  {formatKey(feature)}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </Card>
                    </section>
                  </div>
                ) : (
                  <div className="py-12 text-center text-gray-500">
                    Unable to load signal details. Please try again.
                  </div>
                )}
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </div>
      </Dialog>
    </Transition>
  )
}

interface MetricCardProps {
  label: string
  value: string
  icon?: React.ComponentType<{ className?: string }>
  accent?: string
}

function MetricCard({ label, value, icon: Icon, accent }: MetricCardProps) {
  return (
    <div className="bg-white border rounded-xl p-4">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-wide text-gray-500">{label}</div>
          <div className={`text-lg font-semibold text-gray-900 ${accent ?? ''}`}>{value}</div>
        </div>
        {Icon && (
          <div className="p-2 bg-indigo-50 rounded-full">
            <Icon className="h-5 w-5 text-indigo-600" />
          </div>
        )}
      </div>
    </div>
  )
}

interface CardProps {
  title: string
  icon?: React.ComponentType<{ className?: string }>
  children: React.ReactNode
}

function Card({ title, icon: Icon, children }: CardProps) {
  return (
    <div className="border rounded-xl p-4 bg-white shadow-sm">
      <div className="flex items-center gap-2 mb-3">
        {Icon && <Icon className="h-4 w-4 text-indigo-500" />}
        <h4 className="text-sm font-semibold text-gray-700">{title}</h4>
      </div>
      {children}
    </div>
  )
}

function EmptyState({ message }: { message: string }) {
  return <div className="text-sm text-gray-400">{message}</div>
}

function formatKey(key: string): string {
  return key.replace(/_/g, ' ')
}

