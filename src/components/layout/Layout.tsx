import React, { useState } from 'react';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { Footer } from './Footer';
import { IntroSplash } from '../ui/IntroSplash';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: 'var(--bg-primary)' }}>
      <IntroSplash />
      {/* Sidebar navigation */}
      <Sidebar isOpen={isSidebarOpen} onClose={() => setIsSidebarOpen(false)} />

      {/* Main app container */}
      <div
        className="app-main-content"
        style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          minWidth: 0,
          marginLeft: '292px',
        }}
      >
        <Header sidebarOpen={isSidebarOpen} onToggleSidebar={() => setIsSidebarOpen((prev) => !prev)} />
        <main className="vf-app-content" style={{ flex: 1, padding: '32px 36px', maxWidth: '1440px', width: '100%', margin: '0 auto' }}>
          {children}
        </main>
        <Footer />
      </div>

      <style>{`
        @media (max-width: 900px) {
          .app-main-content {
            margin-left: 0 !important;
          }
          .vf-app-content {
            min-width: 0;
            padding: 16px 12px !important;
          }
        }
        @media (max-width: 480px) {
          .vf-app-content { padding: 10px 8px !important; }
        }
      `}</style>
    </div>
  );
};
