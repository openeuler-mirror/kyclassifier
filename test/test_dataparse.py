# -*- coding: utf-8 -*-
"""
# **********************************************************************************
# Copyright (c) KylinSoft Co., Ltd. 2024.All rights reserved.
# [kyclassifier] licensed under the Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#     http://license.coscl.org.cn/MulanPSL2
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND, EITHER EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT, MERCHANTABILITY OR FIT FOR A PARTICULAR
# PURPOSE.
# See the Mulan PSL v2 for more details.
# **********************************************************************************
"""

import unittest
from types import SimpleNamespace
from unittest import mock

from src.utils.dataparse import ISODataParse, RepoDataParse, LocalInstalledDataParse, RpmInfo
from src.utils.repocheck import RepoCheck


class TestDataParse(unittest.TestCase):
    """
        DataParse模块单元测试
    """

    def setUp(self):
        self.files_path = ['/opt/kyclassifier/iso_parse/repodata/repomd.xml',
                           '/opt/kyclassifier/iso_parse/repodata/test_primary.xml.gz',
                           '/opt/kyclassifier/iso_parse/repodata/test_filelists.xml.gz',
                           ]
        
    def tearDown(self):
        pass

    def _init_iso_dataparse(self):
        """
            Try to init iso_dataparse object
        Returns:
            bool
        """
        try:
            self.iso_dataparse = ISODataParse(self.files_path)
            return True
        except:
            return False
        
    def _init_local_dataparse(self):
        """
            Try to init local_dataprase object
        Returns:
            bool
        """
        try:
            self.local_dataparse = LocalInstalledDataParse()
            return True
        except:
            return False

    def test_iso_get_pkgname_set(self):
        """
            Test class ISODataParse method get_pkgname_set()
        Returns:
            set()
        """
        if not self._init_iso_dataparse():
            self.skipTest("Init iso_dataparse failed, test skiped!")
        result = self.iso_dataparse.get_pkgname_set(self.files_path)
        self.assertIsInstance(result, set, "get_pkgname_set test failed!")

    def test_iso_get_pkgsinfo_list(self):
        """
            Test class ISODataParse method get_pkgname_set()
        Returns:
            list
        """
        if not self._init_iso_dataparse():
            self.skipTest("Init iso_dataparse failed, test skiped!")
        result = self.iso_dataparse.get_pkgsinfo_list(self.files_path)
        self.assertIsInstance(result, list, "get_pkgsinfo_list test failed!")

    def test_iso_get_pkginfo_byname(self):
        """
            Test class ISODataParse method get_pkginfo_byname()
        Args:
            pkgname (str)
        Returns:
            result (list) [info1,info2]
        """
        if not self._init_iso_dataparse():
            self.skipTest("Init iso_dataparse failed, test skiped!")
        pkgname = 'kernel'
        result = self.iso_dataparse.get_pkginfo_byname(pkgname)
        self.assertIsInstance(result, list, "get_pkginfo_byname test failed!")
    
    def test__list2dict(self):
        """
            Test class ISODataParse method _list2dict()
        Args:
            dict_list (list): [d1,d2,...]
            key (str)
        Returns:
            res (dict): {d[key]:[d1,d2,...], ...}
        """
        dict_list = [{'pkgname':'aaa'},
                     {'pkgname':'bbb'}]
        key = 'pkgname'
        result = ISODataParse._list2dict(dict_list,key)
        self.assertIsInstance(result,dict,"_list2dict test failed!")
    
    def test_repo__load_data(self):
        """
            Test class RepoDataParse method _load_data()
        Returns:
            list
        """
        if not RepoCheck.check():
            self.skipTest("Repo check failed, test skiped!")
        result = RepoDataParse._load_data()
        self.assertIsInstance(result,list,"_load_data test failed!")
            
    def test_repo_get_pkgname_set(self):
        """
            Test class RepoDataParse method get_pkgname_set()
        Returns:
            set
        """
        if not RepoCheck.check():
            self.skipTest("Repo check failed, test skiped!")
        result = RepoDataParse.get_pkgname_set()
        self.assertIsInstance(result,set,"get_pkgname_set test failed!")

    def test_repo_get_pkgsinfo_list(self):
        """
            Test class RepoDataParse method get_pkgsinfo_list()
        Returns:
            list
        """
        if not RepoCheck.check():
            self.skipTest("Repo check failed, test skiped!")
        result = RepoDataParse.get_pkgsinfo_list()
        self.assertIsInstance(result,list,"get_pkgsinfo_list test failed!")

    def test_repo_list2dict(self):
        """
            Test class RepoDataParse method _list2dict()
        Returns:
            list
        """
        if not RepoCheck.check():
            self.skipTest("Repo check failed, test skiped!")
        dict_list = [{'pkgname':'aaa'},
                     {'pkgname':'bbb'}]
        key = 'pkgname'
        result = RepoDataParse._list2dict(dict_list,key)
        self.assertIsInstance(result,dict,"_list2dict test failed!")

    def test_repo_get_pkgname_set_skips_invalid_repo_records(self):
        added = []

        class FakeQuery:
            def available(self):
                return []

        class FakeSack:
            def query(self):
                return FakeQuery()

        class FakeRepos:
            def add_new_repo(self, repo_id, conf, baseurl=None, sslverify=0):
                added.append((repo_id, baseurl))

        class FakeBase:
            def __init__(self):
                self.conf = object()
                self.repos = FakeRepos()
                self.sack = FakeSack()
            def __enter__(self):
                return self
            def __exit__(self, exc_type, exc, tb):
                return False
            def fill_sack(self, load_system_repo=False):
                return None

        repos = [
            {'repo_id': 'valid', 'baseurl': 'http://example.com'},
            {'repo_id': 'missing-url'},
            {'baseurl': 'http://missing-id'},
        ]
        with mock.patch.object(RepoDataParse, '_load_data', return_value=repos), \
            mock.patch('src.utils.dataparse.dnf.Base', FakeBase):
            result = RepoDataParse.get_pkgname_set()
        self.assertEqual(result, set(), "get_pkgname_set should still return a set")
        self.assertEqual(added, [('valid', ['http://example.com'])], "Only valid repo records should be added")

    def test_local_get_pkgname_set(self):
        """
            Test class LocalInstalledDataParse method get_pkgname_set()
        Returns:
            set
        """
        result = LocalInstalledDataParse.get_pkgname_set()
        self.assertIsInstance(result,set,"get_pkgname_set test failed!")

    def test_get_pkgsinfo_list(self):
        """
            Test class LocalInstalledDataParse method get_pkgsinfo_list()
        Returns:
            list
        """
        result = LocalInstalledDataParse.get_pkgsinfo_list()
        self.assertIsInstance(result,list,"get_pkgsinfo_list test failed!")

    def test_get_os_vendor(self):
        """
            Test class LocalInstalledDataParse method get_os_vendor()
        Returns:
            set
        """
        if not self._init_local_dataparse():
            self.skipTest("Init local_dataparse failed, test skiped!")
        result = LocalInstalledDataParse.get_os_vendor(self.local_dataparse.pkgs_info)
        self.assertIsInstance(result,str,"get_os_vendor test failed!")

    def test_local_list2dict(self):
        """
            Test class LocalInstalledDataParse method _list2dict()
        Returns:
            list
        """
        input_list = [
            {
                'name' : 'aaa',
                'srcrpm' : 'aaa_srcrpm'
            },
            {
                'name' : 'aaa-devel',
                'srcrpm' : 'aaa_srcrpm'
            },
            {
                'name' : 'bbb',
                'srcrpm' : 'bbb_srcrpm'
            }
        ]
        expect_dict = {
            'aaa_srcrpm' : [
                {
                    'name' : 'aaa',
                    'srcrpm' : 'aaa_srcrpm'
                },
                {
                    'name' : 'aaa-devel',
                    'srcrpm' : 'aaa_srcrpm'
                }
            ],
            'bbb_srcrpm' : [
                {
                    'name' : 'bbb',
                    'srcrpm' : 'bbb_srcrpm'
                }
            ]
        }
        result = LocalInstalledDataParse._list2dict(input_list, 'srcrpm')
        self.assertDictEqual(result,expect_dict,"_list2dict test failed!")

     def test_rpminfo_defaults_missing_group(self):
            pkg = SimpleNamespace(
                name='demo',
                arch='x86_64',
                version='1.0',
                epoch='0',
                release='1',
            )
 	         result = RpmInfo(pkg).as_dict()
            self.assertEqual(result['summary'], "", "RpmInfo should default missing summary to an empty string")
            self.assertEqual(result['description'], "", "RpmInfo should default missing description to an empty string")
            self.assertEqual(result['url'], "", "RpmInfo should default missing url to an empty string")
            self.assertEqual(result['rpm_license'], "", "RpmInfo should default missing license to an empty string")
            self.assertEqual(result['rpm_group'], "", "RpmInfo should default missing group to empty string")
            self.assertEqual(result['rpm_files'], [], "RpmInfo should default missing files to an empty list")
 	 
if __name__ == "__main__":
    unittest.main(verbosity=2)
