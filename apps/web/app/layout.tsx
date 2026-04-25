import './globals.css';
import type { ReactNode } from 'react';

export const metadata = {
  title: 'Video-Gen Dashboard',
  description: 'Orquestador de generación de vídeo',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang='es'>
      <body>
        <main>{children}</main>
      </body>
    </html>
  );
}
