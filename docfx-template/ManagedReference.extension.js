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
  return value.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'section';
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