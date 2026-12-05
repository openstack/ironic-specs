# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import os

import testtools


SPECS_DIR = 'specs'


class TestSymlinks(testtools.TestCase):
    """Validate the symlinks used to list specs under release directories.

    Specs live in a single directory (e.g. ``approved``) and are linked
    into release and status directories (e.g. ``35.0``, ``not-implemented``)
    with relative symlinks. Renaming, moving or deleting a spec without
    updating those links silently drops it from the rendered docs.
    """

    def _find_symlinks(self):
        links = []
        for dirpath, dirnames, filenames in os.walk(SPECS_DIR):
            for name in dirnames + filenames:
                path = os.path.join(dirpath, name)
                if os.path.islink(path):
                    links.append(path)
        return sorted(links)

    def _check_symlink(self, path):
        specs_root = os.path.realpath(SPECS_DIR)
        target = os.readlink(path)

        if os.path.isabs(target):
            return "absolute target '%s'; use a relative path" % target

        resolved = os.path.realpath(path)
        if not os.path.exists(resolved):
            return "broken link to '%s'" % target

        if os.path.commonpath([specs_root, resolved]) != specs_root:
            return "target '%s' is outside of %s/" % (target, SPECS_DIR)

        if not os.path.isfile(resolved):
            return "target '%s' is not a regular file" % target

        if not resolved.endswith('.rst'):
            return "target '%s' is not an .rst file" % target

        if os.path.basename(path) != os.path.basename(resolved):
            return ("link name does not match target name '%s'"
                    % os.path.basename(resolved))

        return None

    def test_symlinks_present(self):
        # Guard against the walk silently finding nothing (e.g. if the
        # test is run from the wrong directory).
        self.assertNotEqual([], self._find_symlinks(),
                            "No symlinks found under %s/" % SPECS_DIR)

    def test_symlinks_valid(self):
        failures = []
        for path in self._find_symlinks():
            msg = self._check_symlink(path)
            if msg:
                failures.append("%s: %s" % (path, msg))
        if failures:
            self.fail("%d invalid symlink(s) detected:\n%s"
                      % (len(failures), "\n".join(failures)))
