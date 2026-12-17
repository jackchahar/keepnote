Name:           keepnote
Version:        %{?keepnote_version}%{!?keepnote_version:0.7.9}
Release:        1%{?dist}
Summary:        Cross-platform note-taking and organization application

License:        GPL-2.0-or-later
URL:            mailto:jackchahar59@gmail.com
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  python3-build
BuildRequires:  python3-installer
BuildRequires:  python3-wheel

Requires:       python3
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk3
Requires:       sqlite-libs
Requires:       hicolor-icon-theme
Requires:       xdg-utils

Recommends:     gtkspell3
Recommends:     gtksourceview3

%description
KeepNote is a cross-platform note-taking application. With KeepNote, you can
store class notes, TODO lists, research notes, journal entries, and paper
outlines in a simple notebook hierarchy with rich-text formatting, inline
images, and full-text search.

%prep
%autosetup -n %{name}-%{version}

%build
python3 -m build --wheel --no-isolation --outdir dist

%install
python3 -m installer --destdir=%{buildroot} dist/*.whl

%files
%license LICENSE LICENSE-MIT NOTICE
%doc README.md CHANGES
%{_bindir}/keepnote
%{python3_sitelib}/keepnote
%{python3_sitelib}/keepnote-*.dist-info
%{_datadir}/applications/keepnote.desktop
%{_datadir}/icons/hicolor/48x48/apps/keepnote.png

%changelog
* Thu Dec 17 2026 Jack Chahar <jackchahar59@gmail.com> - 0.7.9-1
- Rewritten and modernized for Python 3 and GTK 3 (PyGObject) (December 2026)
