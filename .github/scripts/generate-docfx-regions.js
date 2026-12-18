const fs = require('node:fs');
const path = require('node:path');

const sourcePath = path.join(__dirname, '..', '..', 'BrukerSprRemoteAPI', 'IBrukerSprRemoteService.cs');
const outputPath = path.join(__dirname, '..', '..', '.docfx', 'service-api-regions.json');

function parseRegions(source) {
  const lines = source.split(/\r?\n/);
  const stack = [];
  const regions = [];

  lines.forEach((line, index) => {
    const directive = /^\s*#\s*(region|endregion)\b(.*)$/.exec(line);
    if (!directive) return;

    if (directive[1] === 'region') {
      const name = directive[2].trim();
      if (!name) {
        throw new Error(`Unnamed #region directive at line ${index + 1}`);
      }
      stack.push({ name, startLine: index, isTopLevel: stack.length === 0 });
      return;
    }

    if (stack.length === 0) {
      throw new Error(`Unmatched #endregion directive at line ${index + 1}`);
    }

    const region = stack.pop();
    if (region.isTopLevel) {
      regions.push({ name: region.name, startLine: region.startLine, endLine: index });
    }
  });

  if (stack.length > 0) {
    const region = stack[stack.length - 1];
    throw new Error(`Unclosed #region "${region.name}" starting at line ${region.startLine + 1}`);
  }

  return regions;
}

function writeRegionMetadata(source, output) {
  const regions = parseRegions(source);
  if (regions.length === 0) {
    throw new Error('No named top-level #region directives were found');
  }

  fs.mkdirSync(path.dirname(output), { recursive: true });
  fs.writeFileSync(output, `${JSON.stringify({ _serviceApiRegions: regions }, null, 2)}\n`);
  return regions;
}

if (require.main === module) {
  const source = fs.readFileSync(sourcePath, 'utf8');
  const regions = writeRegionMetadata(source, outputPath);
  console.log(`Generated ${regions.length} API regions in ${path.relative(process.cwd(), outputPath)}`);
}

module.exports = { parseRegions, writeRegionMetadata };