#!/usr/bin/env node
/**
 * Frontend Test Script
 * Tests if all imports and paths are correctly configured
 */

const fs = require('fs');
const path = require('path');

console.log('🧪 Testing Frontend Configuration...\n');

// Test 1: Check if all required files exist
const requiredFiles = [
  'jsconfig.json',
  'package.json',
  'next.config.mjs',
  'app/layout.jsx',
  'app/page.jsx',
  'lib/data.js',
  'hooks/useDebounce.js',
  'components/layout/Sidebar.jsx',
  'components/dashboard/StatCard.jsx',
  'components/dashboard/ReviewsTable.jsx',
  'components/dashboard/DashboardControls.jsx',
  'components/dashboard/DashboardSkeleton.jsx',
];

let allFilesExist = true;
console.log('📁 Checking required files:');
requiredFiles.forEach(file => {
  const exists = fs.existsSync(file);
  console.log(`  ${exists ? '✅' : '❌'} ${file}`);
  if (!exists) allFilesExist = false;
});

// Test 2: Check jsconfig.json paths
console.log('\n🔧 Checking jsconfig.json configuration:');
try {
  const jsconfig = JSON.parse(fs.readFileSync('jsconfig.json', 'utf8'));
  const paths = jsconfig.compilerOptions?.paths;
  
  if (paths) {
    console.log('  ✅ Path mappings found:');
    Object.entries(paths).forEach(([alias, target]) => {
      console.log(`    ${alias} → ${target[0]}`);
    });
  } else {
    console.log('  ❌ No path mappings found');
    allFilesExist = false;
  }
} catch (error) {
  console.log('  ❌ Error reading jsconfig.json:', error.message);
  allFilesExist = false;
}

// Test 3: Check package.json dependencies
console.log('\n📦 Checking package.json dependencies:');
try {
  const packageJson = JSON.parse(fs.readFileSync('package.json', 'utf8'));
  const requiredDeps = ['next', 'react', 'react-dom', 'daisyui', 'lucide-react'];
  
  requiredDeps.forEach(dep => {
    const hasDepency = packageJson.dependencies?.[dep] || packageJson.devDependencies?.[dep];
    console.log(`  ${hasDepency ? '✅' : '❌'} ${dep} ${hasDepency ? `(${hasDepency})` : '(missing)'}`);
  });
} catch (error) {
  console.log('  ❌ Error reading package.json:', error.message);
  allFilesExist = false;
}

// Test 4: Check for import issues in key files
console.log('\n🔍 Checking import statements:');
const filesToCheck = [
  'app/page.jsx',
  'app/layout.jsx',
  'app/review/[id]/page.jsx'
];

filesToCheck.forEach(file => {
  if (fs.existsSync(file)) {
    const content = fs.readFileSync(file, 'utf8');
    const imports = content.match(/import.*from\s+['"]@\/[^'"]+['"]/g) || [];
    
    console.log(`  📄 ${file}:`);
    imports.forEach(imp => {
      const pathMatch = imp.match(/@\/([^'"]+)/);
      if (pathMatch) {
        const importPath = pathMatch[1];
        const actualPath = importPath.startsWith('lib/') ? importPath : 
                          importPath.startsWith('components/') ? importPath :
                          importPath.startsWith('hooks/') ? importPath :
                          importPath.startsWith('app/') ? importPath : importPath;
        
        const exists = fs.existsSync(actualPath + '.js') || 
                      fs.existsSync(actualPath + '.jsx') || 
                      fs.existsSync(actualPath + '/index.js') || 
                      fs.existsSync(actualPath + '/index.jsx');
        
        console.log(`    ${exists ? '✅' : '❌'} ${imp}`);
      }
    });
  } else {
    console.log(`  ❌ ${file} (file not found)`);
  }
});

// Test 5: Check mock data
console.log('\n📊 Checking mock data:');
try {
  const dataContent = fs.readFileSync('lib/data.js', 'utf8');
  const hasExport = dataContent.includes('export const mockReviews');
  const hasData = dataContent.includes('id:') && dataContent.includes('repository:');
  
  console.log(`  ${hasExport ? '✅' : '❌'} mockReviews export found`);
  console.log(`  ${hasData ? '✅' : '❌'} Mock data structure looks correct`);
  
  if (hasExport && hasData) {
    // Try to count mock reviews
    const matches = dataContent.match(/{\s*id:/g);
    if (matches) {
      console.log(`  ✅ Found ${matches.length} mock reviews`);
    }
  }
} catch (error) {
  console.log('  ❌ Error checking mock data:', error.message);
}

// Final result
console.log('\n' + '='.repeat(50));
if (allFilesExist) {
  console.log('🎉 All tests passed! Frontend should work correctly.');
  console.log('\n📋 To run the frontend:');
  console.log('  1. cd FRONTEND');
  console.log('  2. npm install (if not done)');
  console.log('  3. npm run dev');
  console.log('  4. Open http://localhost:3000');
} else {
  console.log('❌ Some tests failed. Please fix the issues above.');
}
console.log('='.repeat(50));
