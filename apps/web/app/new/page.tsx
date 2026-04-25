'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';

import { ProviderSelector } from '@/components/ProviderSelector';
import { createProject, getProviders } from '@/lib/api';

export default function NewProjectPage() {
  const [name, setName] = useState('');
  const [brief, setBrief] = useState('');
  const [providers, setProviders] = useState<Record<string, string[]>>({});
  const [selectedProviders, setSelectedProviders] = useState<Record<string, string>>({});
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    getProviders()
      .then((loaded) => {
        setProviders(loaded);
        const defaults: Record<string, string> = {};
        Object.entries(loaded).forEach(([step, options]) => {
          defaults[step] = options[0] ?? '';
        });
        setSelectedProviders(defaults);
      })
      .catch(() => setProviders({}));
  }, []);

  const onSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    try {
      const project = await createProject({ name, brief, provider_config: selectedProviders });
      window.location.href = `/projects/${project.id}`;
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <h1>Nuevo proyecto</h1>
      <form className='card' onSubmit={onSubmit}>
        <p>
          <label>
            Nombre
            <br />
            <input value={name} onChange={(e) => setName(e.target.value)} required />
          </label>
        </p>
        <p>
          <label>
            Brief
            <br />
            <textarea value={brief} onChange={(e) => setBrief(e.target.value)} rows={4} />
          </label>
        </p>
        <button disabled={saving} type='submit'>
          {saving ? 'Creando...' : 'Crear y encolar'}
        </button>
        <Link href='/' style={{ marginLeft: 8 }}>
          Volver
        </Link>
      </form>

      <ProviderSelector
        providers={providers}
        value={selectedProviders}
        onChange={setSelectedProviders}
      />
    </>
  );
}
