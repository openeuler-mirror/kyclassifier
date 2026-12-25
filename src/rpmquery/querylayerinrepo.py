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

import json
import dnf
from .rpmquery import RpmQuery
from src.main.alglayer import AlgLayer
from src.utils.depparse import RepoDepParse
from src.utils.repocheck import RepoCheck
from src.utils.config import BaseConfig
from src.rpmquery.rpmcheck import RpmCheck
from src.log.logger import logger

class QueryLayerInRepo(RpmQuery):
    
    def __init__(self,rpm):
        self._rpm = rpm

    @classmethod
    def run(cls,args):
        """
            入口函数
        Returns:
            layer (int)
        """
        rpm = args[0]
        if not cls.check(rpm):
            return -1
        obj = cls(rpm)
        layer = obj.get_rpm_layer()
        logger.info("RPM file: {}\nRPM layer in Repo: {}".format(rpm,layer))
        return layer

    def get_rpm_layer(self):
        """查询rpm层级
        """
        layers = []
        rpmdeps = self._get_rpmdeps()
        if rpmdeps is None:
            return -1
        repopkgs_layer = self._get_repopkgs_layer()
        for p in rpmdeps:
            l = repopkgs_layer.get(p,0)
            layers.append(l)
        return max(layers) if layers else -1

    def _get_rpmdeps(self):
        """获取rpm包在repo中的南向依赖包
        """
        rpminfo = RpmQuery.get_rpminfo(self.rpm)
        req_objs = self._query_from_repo(provides=rpminfo.requires)
        req_l = {req_obj.name for req_obj in req_objs}
        return list(req_l)

    def _get_repopkgs_layer(self):
        """获取repopkgs的分层结果
        """
        dep_obj = RepoDepParse()
        init_f = BaseConfig.LAYERDATA 
        return AlgLayer.run(dep_obj, init_f)

    def _query_from_repo(self, **args):
        try:
            with open(BaseConfig.REPODATA, 'r') as f:
                repos = json.load(f)
        except Exception as e:
            logger.error("Failed to read or parse the file:{}".format(e))
            return None
        try:
            with dnf.Base() as base:
                conf = base.conf
                for r in repos:
                    repo_id = r.get('repo_id')
                    baseurl = r.get('baseurl')
                    if not repo_id or not baseurl:
                        continue
                    base.repos.add_new_repo(
                        repo_id,
                        conf,
                        baseurl = [baseurl],
                        sslverify=0,
                    )
                base.fill_sack(load_system_repo=False)
                enabled_repo={}
                for repo in base.repos.iter_enabled():
                    enabled_repo[repo.id] = repo.baseurl.__str__()
                if enabled_repo:
                    logger.info('Enabled repositories: {}'.format(enabled_repo))
                q = base.sack.query()
                req_objs = q.filter(**args)
        except Exception as e:
            logger.error("Failed to query from repo:{}".format(e))
            return None
        return req_objs

    
    @classmethod
    def check(cls,rpm):
        """检查输入rpm以及配置的repo
        Returns:
            bool
        """
        if RpmCheck.check(rpm) and RepoCheck.check():
            return True
        return False


    @property
    def rpm(self):
        return self._rpm
