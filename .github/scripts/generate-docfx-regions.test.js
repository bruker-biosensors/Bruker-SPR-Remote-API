const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const { parseRegions } = require('./generate-docfx-regions');
const { groupMethods, postTransform } = require('../../docfx-template/ManagedReference.extension');

test('parses the five named regions from the service interface with zero-based ranges', () => {
  const sourcePath = path.join(__dirname, '..', '..', 'BrukerSprRemoteAPI', 'IBrukerSprRemoteService.cs');
  const regions = parseRegions(fs.readFileSync(sourcePath, 'utf8'));

  assert.deepEqual(regions.map(region => region.name), [
    'Get information about methods',
    'Get information about runsets',
    'Prepare and run assays',
    'Maintenance',
    'Status'
  ]);
  const sourceLines = fs.readFileSync(sourcePath, 'utf8').split(/\r?\n/);
  assert.deepEqual(regions[0], {
    name: 'Get information about methods',
    startLine: sourceLines.findIndex(line => /^\s*#region Get information about methods\s*$/.test(line)),
    endLine: sourceLines.findIndex(line => /^\s*#endregion\b/.test(line))
  });
});

test('groups methods by source line and retains unmatched methods in their original order', () => {
  const regions = [
    { name: 'First', startLine: 10, endLine: 20 },
    { name: 'Second', startLine: 30, endLine: 40 }
  ];
  const methods = [
    { id: 'second-later', source: { startLine: 35 } },
    { id: 'outside-first', source: { startLine: 5 } },
    { id: 'first-later', source: { startLine: 19 } },
    { id: 'first-earlier', source: { startLine: 10 } },
    { id: 'boundary', source: { startLine: 20 } },
    { id: 'second-first', source: { startLine: 30 } },
    { id: 'without-source' }
  ];

  const grouped = groupMethods(methods, regions);

  assert.deepEqual(grouped.map(method => method.id), [
    'first-earlier', 'first-later', 'second-first', 'second-later',
    'outside-first', 'boundary', 'without-source'
  ]);
  assert.deepEqual(grouped.filter(method => method._apiRegionHeading).map(method => method._apiRegionHeading), [
    'First', 'Second'
  ]);
  assert.equal(grouped.find(method => method.id === 'first-earlier')._apiRegionTitle, 'First');
  assert.equal(grouped.find(method => method.id === 'boundary')._apiRegionTitle, null);
});

test('creates unique heading IDs and overview links only for regions with methods', () => {
  const model = {
    uid: 'BrukerSprRemoteAPI.IBrukerSprRemoteService',
    _serviceApiRegions: [
      { name: 'Same Name', startLine: 10, endLine: 20 },
      { name: 'Same Name', startLine: 30, endLine: 40 },
      { name: 'Same-Name', startLine: 50, endLine: 60 },
      { name: 'Empty', startLine: 70, endLine: 80 }
    ],
    children: [{ inMethod: true, children: [
      { id: 'first', source: { startLine: 11 } },
      { id: 'second', source: { startLine: 31 } },
      { id: 'slug-collision', source: { startLine: 51 } }
    ] }]
  };

  const transformed = postTransform(model);
  const category = transformed.children[0];

  assert.deepEqual(category._apiRegions, [
    { name: 'Same Name', id: 'api-region-same-name' },
    { name: 'Same Name', id: 'api-region-same-name-2' },
    { name: 'Same-Name', id: 'api-region-same-name-3' }
  ]);
  assert.equal(category._hasApiRegions, true);
  assert.equal(category.children.find(method => method.id === 'slug-collision')._apiRegionId, 'api-region-same-name-3');

  const emptyCategory = postTransform({
    uid: 'BrukerSprRemoteAPI.IBrukerSprRemoteService',
    _serviceApiRegions: [{ name: 'Empty', startLine: 10, endLine: 20 }],
    children: [{ inMethod: true, children: [{ id: 'outside', source: { startLine: 30 } }] }]
  }).children[0];
  assert.deepEqual(emptyCategory._apiRegions, []);
  assert.equal(emptyCategory._hasApiRegions, false);
});

test('assigns unique PDF IDs to API detail headings without replacing existing anchors', () => {
  const model = {
    uid: 'BrukerSprRemoteAPI.Root',
    id: 'root-anchor',
    summary: '<h3 id="pdf-toc-brukersprremoteapi-root-parameters">Existing heading</h3>',
    syntax: { parameters: [{}], return: {}, typeParameters: [{}] },
    exceptions: [{}],
    children: [
      { uid: 'BrukerSprRemoteAPI.Root.First', name: [{ value: 'Repeated heading' }], syntax: { parameters: [{}], return: {} } },
      { uid: 'BrukerSprRemoteAPI.Root.Second', name: [{ value: 'Repeated heading' }], syntax: { parameters: [{}], return: {} } },
      { uid: 'BrukerSprRemoteAPI.Root.Third', fieldValue: {}, propertyValue: {}, eventType: {} }
    ]
  };

  const transformed = postTransform(model);

  assert.equal(transformed.id, 'root-anchor');
  assert.deepEqual(transformed._pdfHeadingIds, {
    parameters: 'pdf-toc-brukersprremoteapi-root-parameters-2',
    returns: 'pdf-toc-brukersprremoteapi-root-returns',
    typeParameters: 'pdf-toc-brukersprremoteapi-root-typeparameters',
    exceptions: 'pdf-toc-brukersprremoteapi-root-exceptions'
  });
  assert.deepEqual(transformed.children.map(child => child._pdfHeadingIds), [
    {
      parameters: 'pdf-toc-brukersprremoteapi-root-first-parameters',
      returns: 'pdf-toc-brukersprremoteapi-root-first-returns'
    },
    {
      parameters: 'pdf-toc-brukersprremoteapi-root-second-parameters',
      returns: 'pdf-toc-brukersprremoteapi-root-second-returns'
    },
    {
      fieldValue: 'pdf-toc-brukersprremoteapi-root-third-fieldvalue',
      propertyValue: 'pdf-toc-brukersprremoteapi-root-third-propertyvalue',
      eventType: 'pdf-toc-brukersprremoteapi-root-third-eventtype'
    }
  ]);
});

test('transforms only method children on the target interface', () => {
  const model = {
    uid: 'BrukerSprRemoteAPI.IBrukerSprRemoteService',
    _serviceApiRegions: [{ name: 'First', startLine: 10, endLine: 20 }],
    children: [
      { inMethod: true, children: [{ id: 'later', source: { startLine: 15 } }, { id: 'earlier', source: { startLine: 11 } }] },
      { inProperty: true, children: [{ id: 'property' }] }
    ]
  };

  const transformed = postTransform(model);

  assert.deepEqual(transformed.children[0].children.map(method => method.id), ['earlier', 'later']);
  assert.deepEqual(transformed.children[1].children, [{ id: 'property' }]);
  const otherModel = {
    uid: 'Other.Interface',
    children: [{ inMethod: true, children: [{ id: 'other-method', source: { startLine: 15 } }] }]
  };
  postTransform(otherModel);
  assert.equal(otherModel.children[0]._hasApiRegions, undefined);
  assert.equal(otherModel.children[0]._apiRegions, undefined);
});

test('keeps nested regions within their top-level documentation subsection', () => {
  const regions = parseRegions([
    '#region Outer',
    'method one',
    '#region Inner',
    'method two',
    '#endregion Inner',
    'method three',
    '#endregion Outer'
  ].join('\n'));

  assert.deepEqual(regions, [{ name: 'Outer', startLine: 0, endLine: 6 }]);
});

test('rejects unmatched, unclosed, and unnamed region directives', () => {
  assert.throws(() => parseRegions('#endregion'), /Unmatched #endregion/);
  assert.throws(() => parseRegions('#region Open'), /Unclosed #region/);
  assert.throws(() => parseRegions('#region\n#endregion'), /Unnamed #region/);
});