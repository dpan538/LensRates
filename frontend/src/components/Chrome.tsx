import type { ReactNode } from "react";

const links = [
  { href: "/lenses", label: "镜头评分" },
  { href: "/cameras", label: "相机评分" },
  { href: "/sources", label: "数据来源" },
  { href: "/about-data", label: "服务声明" },
];

export function Chrome({ children }: { children: ReactNode }) {
  return (
    <div data-theme="lensrate">
      <header className="topbar">
        <a className="brand" href="/"><strong>LensRate</strong><span>镜头与相机评分</span></a>
        <nav>
          {links.map((link) => (
            <a key={link.href} href={link.href}>{link.label}</a>
          ))}
          <span className="language-toggle"><strong>中文</strong><span>EN</span></span>
        </nav>
      </header>
      <main className="page-shell">{children}</main>
    </div>
  );
}
