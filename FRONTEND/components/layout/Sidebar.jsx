"use client";

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Settings, GitPullRequest } from 'lucide-react';
import { useState, useEffect } from 'react';

const Sidebar = () => {
  const pathname = usePathname();
  const [activePath, setActivePath] = useState(pathname);

  useEffect(() => {
    console.log(`Sidebar: Pathname changed to ${pathname}`);
    setActivePath(pathname);
  }, [pathname]);

  const navItems = [
    { href: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { href: '/settings', icon: Settings, label: 'Settings' },
  ];

  return (
    <aside className="w-64 bg-base-200 text-base-content flex-shrink-0 hidden md:flex flex-col transition-all duration-300 shadow-lg">
      <div className="flex items-center justify-center h-20 border-b border-base-300/50 bg-base-300/20">
        <GitPullRequest className="w-8 h-8 text-primary animate-pulse" />
        <h1 className="ml-3 text-2xl font-bold text-base-content">AI Reviewer</h1>
      </div>
      <nav className="flex-1 p-4">
        <ul className="menu space-y-2">
          {navItems.map((item) => (
            <li key={item.href}>
              <Link
                href={item.href}
                className={`flex items-center p-3 rounded-lg transition-all duration-200 ease-in-out transform hover:scale-105 hover:shadow-md ${
                  activePath === item.href 
                    ? 'bg-primary text-primary-content font-semibold shadow-lg' 
                    : 'hover:bg-base-300'
                }`}
              >
                <item.icon className="w-5 h-5 mr-4" />
                <span>{item.label}</span>
              </Link>
            </li>
          ))}
        </ul>
      </nav>
      <div className="p-4 border-t border-base-300/50">
        <div className="text-center text-xs text-base-content/60">
          <p>&copy; {new Date().getFullYear()} AI Reviewer Inc.</p>
          <p className="mt-1">All rights reserved.</p>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;