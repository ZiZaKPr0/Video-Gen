import Link from 'next/link';

import { JobMonitor } from '@/components/JobMonitor';
import { RequeueButton } from '@/components/RequeueButton';
import { getJobsByProject, getProject } from '@/lib/api';

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function ProjectDetailPage({ params }: PageProps) {
  const { id } = await params;
  const projectId = Number(id);
  const project = Number.isFinite(projectId) ? await getProject(projectId).catch(() => null) : null;
  const jobs = Number.isFinite(projectId) ? await getJobsByProject(projectId).catch(() => []) : [];
  const latestJob = jobs[0];

  return (
    <>
      <h1>Proyecto #{id}</h1>
      <div className='card'>
        <p>
          <strong>Nombre:</strong> {project?.name ?? '-'}
        </p>
        <p>
          <strong>Brief:</strong> {project?.brief ?? '-'}
        </p>
        <p>
          <strong>Config de providers:</strong>
        </p>
        <pre>{JSON.stringify(project?.provider_config ?? {}, null, 2)}</pre>
        {Number.isFinite(projectId) ? <RequeueButton projectId={projectId} /> : null}
      </div>
      {latestJob ? <JobMonitor jobId={latestJob.id} /> : <p>Sin jobs para este proyecto.</p>}
      <Link href='/'>Volver al dashboard</Link>
    </>
  );
}
