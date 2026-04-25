'use client';

import { enqueueProject } from '@/lib/api';

type Props = {
  projectId: number;
};

export function RequeueButton({ projectId }: Props) {
  const onClick = async () => {
    await enqueueProject(projectId);
    window.location.reload();
  };

  return (
    <button className='secondary' type='button' onClick={onClick}>
      Reencolar pipeline
    </button>
  );
}
