'use client';

import { useEffect, useState } from 'react';

type Props = {
  jobId: number;
};

type JobUpdate = {
  status: string;
  progress: number;
  current_step?: string | null;
  error?: string | null;
};

export function JobMonitor({ jobId }: Props) {
  const [event, setEvent] = useState<JobUpdate | null>(null);

  useEffect(() => {
    const apiBase = process.env.NEXT_PUBLIC_API_BASE ?? 'http://127.0.0.1:8000';
    const wsBase = apiBase.replace(/^http/, 'ws');
    const socket = new WebSocket(`${wsBase}/ws/jobs/${jobId}`);

    socket.onmessage = (message) => {
      const payload = JSON.parse(message.data) as JobUpdate;
      setEvent(payload);
    };

    return () => socket.close();
  }, [jobId]);

  return (
    <div className='card'>
      <h3>Monitor job #{jobId}</h3>
      <p>
        Estado: <strong>{event?.status ?? 'conectando...'}</strong>
      </p>
      <p>Paso actual: {event?.current_step ?? '-'}</p>
      <p>Progreso: {Math.round((event?.progress ?? 0) * 100)}%</p>
      <div
        style={{
          width: '100%',
          height: 10,
          borderRadius: 999,
          background: '#263346',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: `${Math.max(0, Math.min(100, Math.round((event?.progress ?? 0) * 100)))}%`,
            height: '100%',
            background: '#2e7df6',
          }}
        />
      </div>
      {event?.error ? <p>Error: {event.error}</p> : null}
    </div>
  );
}
