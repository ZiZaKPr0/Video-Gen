'use client';

import { useEffect, useState } from 'react';

import { getTowerStatus, type TowerStatus } from '@/lib/api';

export function TowerStatusBadge() {
  const [status, setStatus] = useState<TowerStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;

    const tick = async () => {
      try {
        const next = await getTowerStatus();
        if (mounted) {
          setStatus(next);
          setError(null);
        }
      } catch {
        if (mounted) {
          setStatus(null);
          setError('offline');
        }
      }
    };

    tick();
    const timer = setInterval(tick, 5000);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, []);

  const online = status?.online && !error;

  return (
    <div className='card'>
      <div className='row'>
        <span className={`badge ${online ? 'online' : 'offline'}`}>
          Torre {online ? 'online' : 'offline'}
        </span>
        {online ? <span>GPU {status?.gpu_busy ? 'ocupada' : 'disponible'}</span> : null}
      </div>
      {!online ? (
        <p>
          La torre parece apagada. Enciende el enchufe Tapo desde el móvil y espera 30-60 segundos.
        </p>
      ) : null}
    </div>
  );
}
