# Rewritten and modernized for Python 3 & GTK 3 by Jack Chahar <jackchahar59@gmail.com> (December 2026),
# based on original KeepNote.
# Distributed under the terms of the GNU General Public License v2 or later (GPL-2+)
# $Header: $
EAPI=8

PYTHON_COMPAT=( python3_{10..13} )
DISTUTILS_USE_PEP517=setuptools
inherit distutils-r1

DESCRIPTION="Cross-platform note-taking application (Python 3 / GTK 3 edition)"
HOMEPAGE="mailto:jackchahar59@gmail.com"
SRC_URI="${P}.tar.gz"

LICENSE="GPL-2+"
KEYWORDS="amd64 ~arm64 x86"
SLOT="0"
IUSE="spell"

RDEPEND="
	dev-python/pygobject[${PYTHON_USEDEP}]
	dev-python/pycairo[${PYTHON_USEDEP}]
	x11-libs/gtk+:3
	spell? ( app-text/gtkspell:3 )
"
DEPEND="${RDEPEND}"

DOCS=( README.md CHANGES NOTICE )
