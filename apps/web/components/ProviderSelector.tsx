'use client';

import { useMemo } from 'react';

type Props = {
  providers: Record<string, string[]>;
  value: Record<string, string>;
  onChange: (next: Record<string, string>) => void;
};

export function ProviderSelector({ providers, value, onChange }: Props) {
  const keys = useMemo(() => Object.keys(providers), [providers]);

  return (
    <div className='card'>
      <h3>Proveedores por paso</h3>
      {keys.length === 0 ? <p>Cargando opciones...</p> : null}
      {keys.map((key) => {
        const options = providers[key] ?? [];
        const selected = value[key] ?? options[0] ?? '';
        return (
          <p key={key}>
            <label>
              <strong>{key}</strong>
              <br />
              <select
                value={selected}
                onChange={(event) => onChange({ ...value, [key]: event.target.value })}
              >
                {options.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </select>
            </label>
          </p>
        );
      })}
    </div>
  );
}
