var serviceInterfaceUid = 'BrukerSprRemoteAPI.IBrukerSprRemoteService';

function regionIndexForLine(line, regions) {
  if (typeof line !== 'number') return -1;

  for (var index = 0; index < regions.length; index++) {
    if (line >= regions[index].startLine && line < regions[index].endLine) {
      return index;
    }
  }

  return -1;
}

function slugify(value) {
  return String(value).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'section';
}

function collectIds(value, ids, visited) {
  if (typeof value === 'string') {
    var match;
    var idAttribute = /\bid\s*=\s*(["'])(.*?)\1/gi;
    while ((match = idAttribute.exec(value)) !== null) {
      ids[match[2]] = true;
    }
    return;
  }
  if (!value || typeof value !== 'object' || visited.indexOf(value) !== -1) return;
  visited.push(value);
  if (Array.isArray(value)) {
    value.forEach(function (item) { collectIds(item, ids, visited); });
    return;
  }
  Object.keys(value).forEach(function (key) {
    if (key === 'id' && typeof value[key] === 'string') {
      ids[value[key]] = true;
    } else {
      collectIds(value[key], ids, visited);
    }
  });
}

function addPdfHeadingIds(model) {
  var usedIds = {};
  collectIds(model, usedIds, []);

  function assign(node) {
    if (!node || typeof node !== 'object') return;

    var sections = [];
    if (node.syntax) {
      if (node.syntax.parameters && node.syntax.parameters.length) sections.push('parameters');
      if (node.syntax.return) sections.push('returns');
      if (node.syntax.typeParameters && node.syntax.typeParameters.length) sections.push('typeParameters');
    }
    if (node.fieldValue) sections.push('fieldValue');
    if (node.propertyValue) sections.push('propertyValue');
    if (node.eventType) sections.push('eventType');
    if (node.exceptions && node.exceptions.length) sections.push('exceptions');

    if (sections.length) {
      node._pdfHeadingIds = node._pdfHeadingIds || {};
      var identity = node.uid || node.id || (node.name && node.name[0] && node.name[0].value) || 'api';
      sections.forEach(function (section) {
        if (node._pdfHeadingIds[section]) return;
        var baseId = 'pdf-toc-' + slugify(identity) + '-' + slugify(section);
        var headingId = baseId;
        var suffix = 2;
        while (usedIds[headingId]) {
          headingId = baseId + '-' + suffix++;
        }
        usedIds[headingId] = true;
        node._pdfHeadingIds[section] = headingId;
      });
    }

    Object.keys(node).forEach(function (key) {
      if (key !== '_pdfHeadingIds') assign(node[key]);
    });
  }

  assign(model);
}

function groupMethods(methods, regions) {
  var grouped = methods.map(function (method, originalIndex) {
    var line = method.source && method.source.startLine;
    return {
      method: method,
      originalIndex: originalIndex,
      line: typeof line === 'number' ? line : Number.MAX_VALUE,
      regionIndex: regionIndexForLine(line, regions)
    };
  });

  grouped.sort(function (left, right) {
    if (left.regionIndex !== right.regionIndex) {
      if (left.regionIndex < 0) return 1;
      if (right.regionIndex < 0) return -1;
      return left.regionIndex - right.regionIndex;
    }
    if (left.regionIndex < 0) return left.originalIndex - right.originalIndex;
    return left.line - right.line || left.originalIndex - right.originalIndex;
  });

  var previousRegionIndex = -1;
  var usedRegionIds = {};
  return grouped.map(function (entry) {
    var method = entry.method;
    method._apiRegionTitle = null;
    method._apiRegionHeading = null;

    if (entry.regionIndex >= 0) {
      var region = regions[entry.regionIndex];
      method._apiRegionTitle = region.name;
      if (entry.regionIndex !== previousRegionIndex) {
        method._apiRegionHeading = region.name;
        var baseId = 'api-region-' + slugify(region.name);
        var regionId = baseId;
        var suffix = 2;
        while (usedRegionIds[regionId]) {
          regionId = baseId + '-' + suffix++;
        }
        usedRegionIds[regionId] = true;
        method._apiRegionId = regionId;
        previousRegionIndex = entry.regionIndex;
      }
    }

    return method;
  });
}

exports.postTransform = function (model) {
  if (!model || typeof model !== 'object') return model;

  addPdfHeadingIds(model);

  if (model.uid !== serviceInterfaceUid || !Array.isArray(model.children)) return model;

  var regions = model._serviceApiRegions;
  if (!Array.isArray(regions) || regions.length === 0) return model;

  model.children.forEach(function (category) {
    if (category.inMethod && Array.isArray(category.children)) {
      category.children = groupMethods(category.children, regions);
      category._apiRegions = category.children.filter(function (method) {
        return method._apiRegionHeading;
      }).map(function (method) {
        return { name: method._apiRegionHeading, id: method._apiRegionId };
      });
      category._hasApiRegions = category._apiRegions.length > 0;
    }
  });
  return model;
};

exports.groupMethods = groupMethods;