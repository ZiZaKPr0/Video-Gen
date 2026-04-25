import Link from 'next/link';

import { SleepTowerButton } from '@/components/SleepTowerButton';
import { TowerStatusBadge } from '@/components/TowerStatusBadge';
import { getProjects } from '@/lib/api';

export default async function HomePage() {
  const projects = await getProjects().catch(() => []);

  return (
    <>
      <h1>Video-Gen Dashboard</h1>
      <TowerStatusBadge />
      <div className='row' style={{ marginBottom: 12 }}>
        <Link href='/new'>
          <button type='button'>Nuevo proyecto</button>
        </Link>
        <SleepTowerButton />
      </div>

      <section>
        <h2>Proyectos</h2>
        {projects.length === 0 ? <p>Aún no hay proyectos.</p> : null}
        {projects.map((project) => (
          <div className='card' key={project.id}>
            <h3>{project.name}</h3>
            <p>{project.brief ?? 'Sin brief'}</p>
            <Link href={`/projects/${project.id}`}>Ver detalle</Link>
          </div>
        ))}
      </section>
    </>
  );
}
