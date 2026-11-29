"use client";

import { useEffect, useRef, useState } from "react";
import { useJobStream } from "@/hooks/useJobStream";

export function useReviewJob(onDone: () => void) {
  const [jobId, setJobId] = useState<string | null>(null);
  const stream = useJobStream(jobId);
  const onDoneRef = useRef(onDone);

  useEffect(() => {
    onDoneRef.current = onDone;
  }, [onDone]);

  useEffect(() => {
    if (stream.done && jobId) {
      onDoneRef.current();
      setJobId(null);
    }
  }, [stream.done, jobId]);

  return {
    jobId,
    startJob: setJobId,
    isRunning: !!jobId && !stream.done,
    progress: stream.progress,
    total: stream.total,
    done: stream.done,
    error: stream.error,
  };
}
