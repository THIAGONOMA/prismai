"use client";

import { useParams } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { synthesisApi, type SynthesisResult } from "@/lib/api/synthesis";
import { useReviewJob } from "@/hooks/useReviewJob";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { Progress } from "@/components/ui/Progress";
import { ForestPlot } from "@/components/prisma/ForestPlot";
import { FunnelPlot } from "@/components/prisma/FunnelPlot";
import { APPROVAL_STATUS } from "@/lib/vocab";
import { useState } from "react";

export default function SynthesisPage() {
  const { reviewId } = useParams() as { reviewId: string };
  const qc = useQueryClient();
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [outcomeKey, setOutcomeKey] = useState("");
  const [outcomeName, setOutcomeName] = useState("");
  const [outcomeTipo, setOutcomeTipo] = useState<"continuous" | "binary">("continuous");
  const [outcomeMeasure, setOutcomeMeasure] = useState<"smd" | "md" | "rr" | "or">("smd");

  const job = useReviewJob(() => {
    qc.invalidateQueries({ queryKey: ["syntheses", reviewId] });
    if (selectedKey) {
      qc.invalidateQueries({ queryKey: ["forest", reviewId, selectedKey] });
      qc.invalidateQueries({ queryKey: ["funnel", reviewId, selectedKey] });
    }
  });

  const { data: synConfig } = useQuery({
    queryKey: ["synthesis-config", reviewId],
    queryFn: () => synthesisApi.getConfig(reviewId).catch(() => null),
  });
  const { data: syntheses } = useQuery({
    queryKey: ["syntheses", reviewId],
    queryFn: () => synthesisApi.list(reviewId),
  });

  const saveConfig = useMutation({
    mutationFn: () => {
      const existing = (synConfig?.config as { outcomes?: Record<string, unknown>[] } | undefined)?.outcomes ?? [];
      const next = [
        ...existing,
        { key: outcomeKey.trim(), nome: outcomeName.trim() || outcomeKey.trim(), tipo: outcomeTipo, measure: outcomeMeasure },
      ];
      return synthesisApi.setConfig(reviewId, { version: "v1", outcomes: next });
    },
    onSuccess: () => {
      setOutcomeKey("");
      setOutcomeName("");
      qc.invalidateQueries({ queryKey: ["synthesis-config", reviewId] });
    },
  });

  const run = useMutation({
    mutationFn: () => synthesisApi.run(reviewId),
    onSuccess: (r) => job.startJob(r.job_id),
  });

  const selected = syntheses?.find((s: SynthesisResult) => s.outcome_key === selectedKey);

  const { data: forest } = useQuery({
    queryKey: ["forest", reviewId, selectedKey],
    queryFn: () => selectedKey ? synthesisApi.forest(reviewId, selectedKey) : null,
    enabled: !!selectedKey,
  });
  const { data: funnel } = useQuery({
    queryKey: ["funnel", reviewId, selectedKey],
    queryFn: () => selectedKey ? synthesisApi.funnel(reviewId, selectedKey) : null,
    enabled: !!selectedKey,
  });

  const approve = useMutation({
    mutationFn: (key: string) => synthesisApi.approve(reviewId, key),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["syntheses", reviewId] }),
  });

  const configuredOutcomes = (synConfig?.config as { outcomes?: { key: string; nome: string; measure: string }[] } | undefined)?.outcomes ?? [];

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">Meta-análise</h2>
        <Button onClick={() => run.mutate()} loading={run.isPending || job.isRunning} disabled={configuredOutcomes.length === 0}>
          {job.isRunning ? "Sintetizando…" : "Executar síntese"}
        </Button>
      </div>

      {run.error && (
        <p className="text-xs text-red-600">{(run.error as Error).message}</p>
      )}

      <Card>
        <h3 className="text-sm font-semibold mb-3 text-zinc-600 dark:text-zinc-400">
          Configuração de desfechos ({configuredOutcomes.length})
        </h3>
        {configuredOutcomes.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-3">
            {configuredOutcomes.map((o) => (
              <Badge key={o.key} className="bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300">
                {o.key} ({o.measure.toUpperCase()})
              </Badge>
            ))}
          </div>
        )}
        <div className="flex flex-wrap gap-2 items-center">
          <Input placeholder="Chave (ex: desempenho)" value={outcomeKey} onChange={(e) => setOutcomeKey(e.target.value)} className="w-44" />
          <Input placeholder="Nome do desfecho" value={outcomeName} onChange={(e) => setOutcomeName(e.target.value)} className="w-48" />
          <select
            value={outcomeTipo}
            onChange={(e) => {
              const t = e.target.value as "continuous" | "binary";
              setOutcomeTipo(t);
              setOutcomeMeasure(t === "continuous" ? "smd" : "rr");
            }}
            className="rounded-lg border border-zinc-300 bg-white px-2 py-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
          >
            <option value="continuous">Contínuo</option>
            <option value="binary">Binário</option>
          </select>
          <select
            value={outcomeMeasure}
            onChange={(e) => setOutcomeMeasure(e.target.value as "smd" | "md" | "rr" | "or")}
            className="rounded-lg border border-zinc-300 bg-white px-2 py-2 text-xs dark:border-zinc-700 dark:bg-zinc-800"
          >
            {outcomeTipo === "continuous" ? (
              <>
                <option value="smd">SMD (Hedges g)</option>
                <option value="md">MD</option>
              </>
            ) : (
              <>
                <option value="rr">RR</option>
                <option value="or">OR</option>
              </>
            )}
          </select>
          <Button variant="secondary" disabled={!outcomeKey.trim()} loading={saveConfig.isPending} onClick={() => saveConfig.mutate()}>
            Adicionar desfecho
          </Button>
        </div>
      </Card>

      {job.isRunning && (
        <Card>
          <p className="text-xs text-zinc-500 mb-2">Síntese em andamento…</p>
          <Progress value={job.progress} max={job.total} indeterminate={job.total === 0} />
        </Card>
      )}

      {syntheses && syntheses.length > 0 && (
        <Card>
          <h3 className="text-sm font-semibold mb-3 text-zinc-600 dark:text-zinc-400">Desfechos</h3>
          <div className="space-y-2">
            {syntheses.map((s: SynthesisResult) => {
              const st = APPROVAL_STATUS[s.status as keyof typeof APPROVAL_STATUS] ?? APPROVAL_STATUS.draft;
              return (
                <div
                  key={s.outcome_key}
                  className={`flex items-center justify-between border rounded-lg p-3 cursor-pointer transition-colors ${
                    selectedKey === s.outcome_key ? "border-zinc-400 dark:border-zinc-500" : "border-zinc-200 dark:border-zinc-700 hover:border-zinc-300"
                  }`}
                  onClick={() => setSelectedKey(s.outcome_key)}
                >
                  <div>
                    <p className="text-sm font-medium">{s.outcome_key}</p>
                    <p className="text-xs text-zinc-500">
                      {s.k_studies} estudos · {s.measure} · I²={(s.i2 ?? 0).toFixed(0)}%
                      {s.pooled_effect != null && ` · efeito pooled: ${s.pooled_effect.toFixed(3)}`}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge className={`${st.bg} ${st.color}`}>{st.label}</Badge>
                    {s.status !== "approved" && (
                      <Button
                        variant="ghost"
                        className="text-xs"
                        onClick={(e) => { e.stopPropagation(); approve.mutate(s.outcome_key); }}
                      >
                        Aprovar
                      </Button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      )}

      {selected && forest && (
        <Card>
          <h3 className="text-sm font-semibold mb-3 text-zinc-600 dark:text-zinc-400">Forest Plot — {selected.outcome_key}</h3>
          <ForestPlot data={forest} />
        </Card>
      )}

      {selected && funnel && (
        <Card>
          <h3 className="text-sm font-semibold mb-3 text-zinc-600 dark:text-zinc-400">Funnel Plot — {selected.outcome_key}</h3>
          <FunnelPlot data={funnel} />
        </Card>
      )}
    </div>
  );
}
