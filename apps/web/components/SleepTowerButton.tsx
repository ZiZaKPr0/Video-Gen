'use client';

import { sleepTower } from '@/lib/api';

export function SleepTowerButton() {
  const onClick = async () => {
    const ok = window.confirm('Esto apagará la torre en 30 segundos. ¿Continuar?');
    if (!ok) return;
    await sleepTower();
    window.alert('Apagado solicitado.');
  };

  return (
    <button className='secondary' onClick={onClick} type='button'>
      Apagar torre
    </button>
  );
}
