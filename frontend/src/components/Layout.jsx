// src/components/Layout.jsx
import React from 'react';
import {Link, useLocation} from 'react-router-dom';

const Layout = ({children}) => {
    const location = useLocation();
    const isHomePage = location.pathname === '/';
    const logoClasses = "is-drawer-close:tooltip is-drawer-close:tooltip-right";


    return(
        <div className="drawer lg:drawer-open">
            <input id="my-drawer-4" type="checkbox" className="drawer-toggle" />
            <div className="drawer-content">
                {/* Navbar */}
                <nav className="navbar w-full bg-base-100">
                <label htmlFor="my-drawer-4" aria-label="open sidebar" className="btn btn-square btn-ghost">
                    {/* Sidebar toggle icon */}
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" strokeLinejoin="round" strokeLinecap="round" strokeWidth="2" fill="none" stroke="currentColor" className="my-1.5 inline-block size-4"><path d="M4 4m0 2a2 2 0 0 1 2 -2h12a2 2 0 0 1 2 2v12a2 2 0 0 1 -2 2h-12a2 2 0 0 1 -2 -2z"></path><path d="M9 4v16"></path><path d="M14 10l2 2l-2 2"></path></svg>
                </label>
                <div className="px-4">ScriptWriter</div>
                </nav>
                {/* Page content here */}
                <main className="w-full h-auto min-h-9/10 mx-auto px-4 py-10 md:px-6 pt-1">
                    {children}
                </main>
                <footer className="footer sm:footer-horizontal footer-center bg-base-100 text-base-content p-4">
                    <aside>
                        <p>Copyright © {new Date().getFullYear()} - All rights reserved by Kbud</p>
                    </aside>
                </footer>
            </div>

            <div className="drawer-side is-drawer-close:overflow-visible">
                <label htmlFor="my-drawer-4" aria-label="close sidebar" className="drawer-overlay"></label>
                <div className="flex min-h-full h-auto flex-col items-start bg-base-100 is-drawer-close:w-14 is-drawer-open:w-64">
                {/* Sidebar content here */}
                <ul className="menu w-full grow h-auto">
                    {/* List item - Projects */}
                    <li>
                    {isHomePage ? (
                        <a className={logoClasses} data-tip="项目创作">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" strokeLinejoin="round" strokeLinecap="round" strokeWidth="2" fill="none" stroke="currentColor" className="my-1.5 inline-block size-4"><path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"></path><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>
                            <span className="is-drawer-close:hidden">项目创作</span>
                        </a>
                    ) : (
                        <Link to="/" className={logoClasses} data-tip="项目创作">
                            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" strokeLinejoin="round" strokeLinecap="round" strokeWidth="2" fill="none" stroke="currentColor" className="my-1.5 inline-block size-4"><path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"></path><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>
                            <span className="is-drawer-close:hidden">项目创作</span>
                        </Link>
                    )}
                    </li>

                    {/* List item - Projects List */}
                    <li>
                    <a href="/projects" className="is-drawer-close:tooltip is-drawer-close:tooltip-right" data-tip="项目列表">
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" strokeLinejoin="round" strokeLinecap="round" strokeWidth="2" fill="none" stroke="currentColor" className="my-1.5 inline-block size-4"><path d="M3 3h18v18H3zM9 8h6M9 12h6M9 16h3"></path></svg>
                        <span className="is-drawer-close:hidden">项目列表</span>
                    </a>
                    </li>

                    {/* Divider */}
                    <div className="divider my-2"></div>

                    {/* List item - Settings */}
                    <li>
                    <button className="is-drawer-close:tooltip is-drawer-close:tooltip-right" data-tip="设置">
                        {/* Settings icon */}
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" strokeLinejoin="round" strokeLinecap="round" strokeWidth="2" fill="none" stroke="currentColor" className="my-1.5 inline-block size-4"><path d="M20 7h-9"></path><path d="M14 17H5"></path><circle cx="17" cy="17" r="3"></circle><circle cx="7" cy="7" r="3"></circle></svg>
                        <span className="is-drawer-close:hidden">设置</span>
                    </button>
                    </li>
                </ul>
                </div>
            </div>
        </div>
    );
};

export default Layout;