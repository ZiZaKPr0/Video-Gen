const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? 'http://127.0.0.1:8000';

export type TowerStatus = {
  online: boolean;
  uptime?: string | null;
  gpu_busy: boolean;
};

export type Project = {
  id: number;
  name: string;
  brief?: string | null;
  provider_config: Record<string, string[] | string | null | undefined> | Record<string, string>;
  created_at: string;
};

export type Job = {
  id: number;
  project_id: number;
  external_job_id?: string | null;
  status: 'pending' | 'running' | 'failed' | 'completed';
  current_step?: string | null;
  progress: number;
  error?: string | null;
  created_at: string;
};

export async function getProjects(): Promise<Project[]> {
  const response = await fetch(`${API_BASE}/projects`, { cache: 'no-store' });
  if (!response.ok) throw new Error('No se pudieron cargar los proyectos');
  return response.json();
}

export type ProjectCreatePayload = {
  name: string;
  brief: string;
  provider_config: Record<string, string>;
};

export async function createProject(payload: ProjectCreatePayload): Promise<Project> {
  const response = await fetch(`${API_BASE}/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('No se pudo crear el proyecto');
  return response.json();
}

export async function getProject(projectId: number): Promise<Project> {
  const response = await fetch(`${API_BASE}/projects/${projectId}`, { cache: 'no-store' });
  if (!response.ok) throw new Error('No se pudo cargar el proyecto');
  return response.json();
}

export async function enqueueProject(projectId: number): Promise<Job> {
  const response = await fetch(`${API_BASE}/projects/${projectId}/enqueue`, { method: 'POST' });
  if (!response.ok) throw new Error('No se pudo reencolar el proyecto');
  return response.json();
}

export async function getTowerStatus(): Promise<TowerStatus> {
  const response = await fetch(`${API_BASE}/tower/status`, { cache: 'no-store' });
  if (!response.ok) throw new Error('No se pudo consultar la torre');
  return response.json();
}

export async function getJobsByProject(projectId: number): Promise<Job[]> {
  const response = await fetch(`${API_BASE}/jobs?project_id=${projectId}`, { cache: 'no-store' });
  if (!response.ok) throw new Error('No se pudieron cargar los jobs');
  return response.json();
}

export async function sleepTower(): Promise<void> {
  const response = await fetch(`${API_BASE}/tower/sleep`, { method: 'POST' });
  if (!response.ok) throw new Error('No se pudo apagar la torre');
}

export async function getProviders(): Promise<Record<string, string[]>> {
  const response = await fetch(`${API_BASE}/providers`, { cache: 'no-store' });
  if (!response.ok) throw new Error('No se pudieron cargar proveedores');
  return response.json();
}
