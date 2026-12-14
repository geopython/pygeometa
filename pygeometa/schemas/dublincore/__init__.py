# =================================================================
#
# Terms and Conditions of Use
#
# Unless otherwise noted, computer program source code of this
# distribution # is covered under Crown Copyright, Government of
# Canada, and is distributed under the MIT License.
#
# The Canada wordmark and related graphics associated with this
# distribution are protected under trademark law and copyright law.
# No permission is granted to use them outside the parameters of
# the Government of Canada's corporate identity program. For
# more information, see
# http://www.tbs-sct.gc.ca/fip-pcim/index-eng.asp
#
# Copyright title to all 3rd party software distributed with this
# software is held by the respective copyright holders as noted in
# those files. Users are asked to read the 3rd Party Licenses
# referenced with those assets.
#
# Copyright (c) 2026 Tom Kralidis
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation
# files (the "Software"), to deal in the Software without
# restriction, including without limitation the rights to use,
# copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the
# Software is furnished to do so, subject to the following
# conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
# OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
# WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
# FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
# OTHER DEALINGS IN THE SOFTWARE.
#
# =================================================================

import ast
import logging
import os
from typing import Union

from lxml import etree
from owslib.catalogue.csw2 import CswRecord

from pygeometa.schemas.base import BaseOutputSchema

LOGGER = logging.getLogger(__name__)
THISDIR = os.path.dirname(os.path.realpath(__file__))


class DublinCoreOutputSchema(BaseOutputSchema):
    """Dublin Core output schema"""

    def __init__(self):
        """
        Initialize object

        :returns: pygeometa.schemas.base.BaseOutputSchema
        """

        description = 'Dublin Core'

        super().__init__('dublincore', description, 'xml', THISDIR)

    def import_(self, metadata: str) -> dict:
        """
        Import metadata into MCF

        :param metadata: string of metadata content

        :returns: `dict` of MCF content
        """

        mcf = {
            'mcf': {
                'version': '2.0',
            },
            'metadata': {
                'dates': {}
            },
            'spatial': {},
            'identification': {
                'extents': {}
            },
            'contact': {},
            'distribution': {}
        }

        LOGGER.debug('Parsing Dublin Core metadata')
        try:
            exml = etree.fromstring(metadata)
        except ValueError:
            exml = etree.fromstring(bytes(metadata, 'utf-8'))

        if exml.tag != 'Record':
            raise ValueError('Not a Dublin Core record')

        m = CswRecord(exml)

        LOGGER.debug('Setting metadata')
        mcf['metadata']['identifier'] = m.identifier

        mcf['metadata']['hierarchylevel'] = m.type
        if m.created:
            mcf['metadata']['dates']['creation'] = m.created
        if m.modified:
            mcf['metadata']['dates']['revision'] = m.modified

        LOGGER.debug('Setting language')
        if m.language:
            mcf['metadata']['language'] = m.language

        mcf['identification']['title'] = m.title
        mcf['identification']['abstract'] = m.abstract

        if m.subjects:
            mcf['identification']['keywords'] = {
                'default': {
                    'keywords': m.subjects
                }
            }

        if m.bbox:
            mcf['identification']['extents'] = {
                'spatial': [{
                    'bbox': [
                        ast.literal_eval(m.bbox.minx),
                        ast.literal_eval(m.bbox.miny),
                        ast.literal_eval(m.bbox.maxx),
                        ast.literal_eval(m.bbox.maxy)
                    ],
                    'crs': 4326
                }]
            }

        if m.uris:
            for c, u in enumerate(m.uris):
                mcf['distribution'][str(c)] = get_link(u)

        return mcf

    def write(self, mcf: dict, stringify: str = True) -> Union[dict, str]:
        raise NotImplementedError


def get_link(link: dict) -> dict:
    """
    Generates an MCF link from an OWSLib Dublin Core URI

    :param link: `dict` of `owslib.catalogue.csw2.CswRecord.uris` object

    :returns: dict of MCF link
    """

    mcf_link = {
        'url': link.get('url'),
        'type': link.get('protocol'),
        'name': link.get('name'),
        'description': link.get('description')
    }

    return mcf_link
