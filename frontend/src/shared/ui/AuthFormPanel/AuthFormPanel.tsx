import type { ReactNode } from 'react';

import './AuthFormPanel.css';

export interface AuthFormPanelProps {
  title: string;
  intro: ReactNode;
  children: ReactNode;
  footer?: ReactNode;
}

export function AuthFormPanel({ title, intro, children, footer }: AuthFormPanelProps) {
  return (
    <div className="auth-screen">
      <div className="auth-screen-panel">
        <h1 className="auth-screen-title">{title}</h1>
        <div className="auth-screen-intro">{intro}</div>
        {children}
        {footer ? <div className="auth-screen-footer">{footer}</div> : null}
      </div>
    </div>
  );
}
