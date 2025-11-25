// ocr_test_wrapper.mjs
// Wrapper script for testing tesseractOCR.js from Python
// Uses ES6 modules - outputs clean JSON to stdout

import Tesseract from 'tesseract.js';
import fs from 'fs';

/**
 * Fix common OCR misreads
 */
function correctOCRErrors(text) {
  let corrected = text;
  
  // Common letter substitutions and spacing fixes
  const corrections = {
    // Fix spacing issues in common Filipino names
    'ES CIO': 'ESTACIO',
    'ES TACIO': 'ESTACIO',
    'MAN GAD LAO': 'MANGADLAO',
    'MANG AD LAO': 'MANGADLAO',
    'MAN GA DLAO': 'MANGADLAO',
    'DE LA CRUZ': 'DELACRUZ',
    'SAN TOS': 'SANTOS',
    'GAR CIA': 'GARCIA',
    'MEN DO ZA': 'MENDOZA',
    'MEN DOZA': 'MENDOZA',
    
    // Common letter confusions
    'MANGADLAC': 'MANGADLAO',
    'ESTAC1O': 'ESTACIO',
    'ESTACI0': 'ESTACIO',
    '0F': 'OF',
    'C0': 'CO',
    
    // Fix common suffixes
    'C$': 'O',
  };
  
  // Apply corrections
  for (const [wrong, right] of Object.entries(corrections)) {
    corrected = corrected.replace(new RegExp(wrong, 'g'), right);
  }
  
  // Remove excessive spaces between letters in words
  corrected = corrected.replace(/\b([A-Z])\s+([A-Z])\s+([A-Z])\s+([A-Z])/g, '$1$2$3$4');
  corrected = corrected.replace(/\b([A-Z])\s+([A-Z])\s+([A-Z])/g, '$1$2$3');
  
  return corrected;
}

/**
 * Calculate Levenshtein distance for fuzzy string matching
 */
function levenshteinDistance(str1, str2) {
  const matrix = [];
  
  for (let i = 0; i <= str2.length; i++) {
    matrix[i] = [i];
  }
  
  for (let j = 0; j <= str1.length; j++) {
    matrix[0][j] = j;
  }
  
  for (let i = 1; i <= str2.length; i++) {
    for (let j = 1; j <= str1.length; j++) {
      if (str2.charAt(i - 1) === str1.charAt(j - 1)) {
        matrix[i][j] = matrix[i - 1][j - 1];
      } else {
        matrix[i][j] = Math.min(
          matrix[i - 1][j - 1] + 1, // substitution
          matrix[i][j - 1] + 1,      // insertion
          matrix[i - 1][j] + 1       // deletion
        );
      }
    }
  }
  
  return matrix[str2.length][str1.length];
}

/**
 * Process ID with OCR - Standalone version for testing
 */
async function processIDWithOCR(imageData) {
  try {
    // Log to stderr so it doesn't interfere with JSON output
    process.stderr.write('🚀 Starting OCR processing...\n');
    
    const { data: { text } } = await Tesseract.recognize(imageData, 'eng', {
      logger: () => {}, // Suppress progress logs for cleaner output
      tessedit_char_whitelist: 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ,.-0123456789',
      tessedit_pageseg_mode: Tesseract.PSM.AUTO,
    });
    
    process.stderr.write('📄 OCR Raw Text completed\n');
    
    // Apply OCR error corrections
    const correctedText = correctOCRErrors(text);
    
    process.stderr.write('📝 OCR Corrections applied\n');
    
    const extractedName = extractNameFromID(correctedText);
    
    return {
      success: !!extractedName,
      name: extractedName,
      rawText: text,
      correctedText: correctedText,
      message: extractedName 
        ? 'Name extracted successfully!' 
        : 'Could not extract name from ID.'
    };
    
  } catch (error) {
    process.stderr.write(`OCR processing error: ${error}\n`);
    return {
      success: false,
      name: null,
      rawText: '',
      correctedText: '',
      message: 'Failed to process ID image.',
      error: error.message
    };
  }
}

/**
 * Extract name from OCR text
 */
function extractNameFromID(text) {
  const lines = text.split('\n').map(line => line.trim().toUpperCase()).filter(line => line.length > 0);
  
  // Try PhilHealth ID first
  const philhealthName = extractPhilHealthName(lines);
  if (philhealthName) return philhealthName;

  // Try Driver's License
  const driversLicenseName = extractDriversLicenseName(lines);
  if (driversLicenseName) return driversLicenseName;

  // Try generic patterns
  const genericName = extractGenericName(lines);
  if (genericName) return genericName;
  
  return null;
}

/**
 * Extract PhilHealth name
 */
function extractPhilHealthName(lines) {
  // PIN pattern: XX-XXXXXXXXX-X or XX.XXXXXXXXX.X (OCR may read hyphens as periods)
  const pinPattern = /\d{2}[-.\s]?\d{9}[-.\s]?\d{1}/;
  
  let pinLineIndex = -1;
  
  // Find PIN line
  for (let i = 0; i < lines.length; i++) {
    if (pinPattern.test(lines[i])) {
      pinLineIndex = i;
      break;
    }
  }
  
  if (pinLineIndex === -1) return null;
  
  // Look at lines after PIN
  for (let i = pinLineIndex + 1; i < Math.min(pinLineIndex + 5, lines.length); i++) {
    let line = lines[i].trim();
    
    if (line.length < 5) continue;
    
    // Skip date/address lines
    if (line.includes('APRIL') || line.includes('JANUARY') || 
        line.includes('FEBRUARY') || line.includes('MARCH') ||
        line.includes('MAY') || line.includes('JUNE') ||
        line.includes('JULY') || line.includes('AUGUST') ||
        line.includes('SEPTEMBER') || line.includes('OCTOBER') ||
        line.includes('NOVEMBER') || line.includes('DECEMBER') ||
        line.includes('SIGNATURE') || line.includes('VALID') ||
        /\d{4}/.test(line) || 
        /STREET|DISTRICT|CITY|BARANGAY|BGY|PACO|TONDO|MANILA|QUEZON|CEBU|DAVAO/i.test(line)) {
      continue;
    }
    
    // Try to extract name pattern from line
    const namePattern = /([A-Z]{2,20})\s*,\s*([A-Z\s]{5,50})/;
    const match = line.match(namePattern);
    
    if (match) {
      const extractedPart = match[0];
      if (isValidPhilHealthName(extractedPart)) {
        return cleanPhilHealthName(extractedPart);
      }
    }
    
    // Fallback: Try whole line
    if (isValidPhilHealthName(line)) {
      return cleanPhilHealthName(line);
    }
  }
  
  // Strategy 2: Look for comma-separated name pattern anywhere
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    
    // Skip header and footer lines
    if (line.includes('REPUBLIC') || line.includes('PHILIPPINES') || 
        line.includes('PHILHEALTH') || line.includes('HEALTH INSURANCE') ||
        line.includes('CORPORATION') || line.includes('SIGNATURE') ||
        pinPattern.test(line)) {
      continue;
    }
    
    // Skip date/address lines
    if (/\d{4}/.test(line) || 
        /STREET|DISTRICT|CITY|BARANGAY|BGY|PACO|TONDO|MANILA|QUEZON|CEBU|DAVAO/i.test(line)) {
      continue;
    }
    
    // PhilHealth name format: LASTNAME, FIRSTNAME MIDDLENAME
    if (line.includes(',') && isValidPhilHealthName(line)) {
      return cleanPhilHealthName(line);
    }
  }
  
  // Strategy 3: Look for longest name-like line
  let longestNameLine = '';
  let maxLength = 0;
  
  for (let line of lines) {
    // Skip header/footer
    if (line.includes('REPUBLIC') || line.includes('PHILIPPINES') || 
        line.includes('PHILHEALTH') || line.includes('HEALTH') ||
        line.includes('INSURANCE') || line.includes('CORPORATION') ||
        line.includes('SIGNATURE') || pinPattern.test(line)) {
      continue;
    }
    
    // Skip date/address lines
    if (/\d/.test(line) || 
        /STREET|DISTRICT|CITY|BARANGAY|BGY|PACO|TONDO|MANILA|QUEZON|CEBU|DAVAO/i.test(line)) {
      continue;
    }
    
    // Only letters and spaces
    if (/^[A-Z\s]+$/.test(line) && line.length >= 10 && line.length <= 60) {
      const words = line.split(/\s+/).filter(w => w.length > 0);
      
      // Must have at least 2 words
      if (words.length >= 2 && words.length <= 5) {
        if (line.length > maxLength) {
          maxLength = line.length;
          longestNameLine = line;
        }
      }
    }
  }
  
  if (longestNameLine) {
    return longestNameLine.trim();
  }
  
  return null;
}

/**
 * Validate PhilHealth name
 */
function isValidPhilHealthName(line) {
  if (!line || line.length < 10 || line.length > 70) return false;

  const cleanLine = line.replace(',', ' ').trim();
  
  // Must contain mostly letters
  const letterCount = (cleanLine.match(/[A-Z]/g) || []).length;
  const totalCount = cleanLine.replace(/\s/g, '').length;
  
  if (letterCount / totalCount < 0.80) return false;
  
  const words = cleanLine.split(/\s+/).filter(w => w.length > 0);
  
  if (words.length < 2 || words.length > 5) return false;
  if (words.some(w => w.length < 2)) return false;
  
  const institutionalTerms = ['CORPORATION', 'DEPARTMENT', 'GOVERNMENT', 
                              'REPUBLIC', 'SIGNATURE', 'INSURANCE', 'HEALTH',
                              'PHILIPPINE', 'PHILIPPINES', 'NATIONAL', 'REGISTRY'];
  
  const hasInstitutionalTerms = words.some(word => 
    institutionalTerms.some(term => word.includes(term))
  );
  
  if (hasInstitutionalTerms) {
    return false;
  }
  
  // Use fuzzy matching to check if any word is close to a common Filipino surname
  const commonSurnames = [
    'MENDOZA', 'GARCIA', 'SANTOS', 'REYES', 'CRUZ', 'DELACRUZ',
    'RAMOS', 'LOPEZ', 'GONZALES', 'FLORES', 'RIVERA', 'GOMEZ',
    'FERNANDEZ', 'TORRES', 'RAMIREZ', 'BAUTISTA', 'LEJARDE',
    'FRANCISCO', 'RODRIGUEZ', 'SANTIAGO', 'AQUINO', 'VILLANUEVA'
  ];
  
  // If any word is similar to a common surname, it's likely valid
  for (const word of words) {
    for (const surname of commonSurnames) {
      const distance = levenshteinDistance(word, surname);
      const similarity = 1 - (distance / Math.max(word.length, surname.length));
      
      if (similarity >= 0.75) {
        return true;
      }
    }
  }
  
  return !hasInstitutionalTerms;
}

/**
 * Clean PhilHealth name
 */
function cleanPhilHealthName(nameString) {
  if (!nameString) return null;
  
  // Remove extra spaces
  let cleaned = nameString.replace(/\s+/g, ' ').trim();
  
  if (cleaned.includes(',')) {
    const parts = cleaned.split(',').map(p => p.trim());
    if (parts.length === 2) {
      const lastName = parts[0].trim();
      const firstMiddle = parts[1].trim();
      return `${firstMiddle} ${lastName}`;
    }
  }
  
  return cleaned;
}

/**
 * Extract Driver's License name
 */
function extractDriversLicenseName(lines) {
  const namePattern = /([A-Z\s]+),\s*([A-Z\s]+)/;
  
  for (let line of lines) {
    // Skip header lines
    if (line.includes('REPUBLIC') || line.includes('PHILIPPINES') || 
        line.includes('DEPARTMENT') || line.includes('TRANSPORTATION') ||
        line.includes('LAND TRANSPORTATION') || line.includes('OFFICE') ||
        line.includes('DRIVER') || line.includes('LICENSE')) {
      continue;
    }
    
    // Skip lines with dates or addresses
    if (/\d{4}/.test(line) || 
        /STREET|DISTRICT|CITY|BARANGAY|BGY/i.test(line)) {
      continue;
    }
    
    const nameMatch = line.match(namePattern);
    if (nameMatch && line.length >= 10 && line.length <= 60) {
      const lastName = nameMatch[1].trim();
      const firstMiddle = nameMatch[2].trim();
      
      // Validate that it looks like a name
      if (/^[A-Z\s]+$/.test(lastName) && /^[A-Z\s]+$/.test(firstMiddle)) {
        return `${firstMiddle} ${lastName}`;
      }
    }
  }
  
  return null;
}

/**
 * Extract generic name
 */
function extractGenericName(lines) {
  for (let line of lines) {
    // Basic validation
    if (line.length < 8 || line.length > 60) continue;
    
    // Must be mostly letters and spaces
    if (!/^[A-Z\s\.]+$/.test(line)) continue;
    
    // Skip common non-name terms
    if (line.includes('MALE') || line.includes('FEMALE') ||
        line.includes('PHL') || line.includes('NCR') ||
        line.includes('REPUBLIC') || line.includes('PHILIPPINES') ||
        line.includes('SIGNATURE') || line.includes('DATE')) {
      continue;
    }
    
    const words = line.split(/\s+/).filter(word => word.length > 1);
    
    // Must have 2-5 words
    if (words.length >= 2 && words.length <= 5) {
      return line.trim();
    }
  }
  
  return null;
}

// Main execution
async function main() {
  try {
    // Get image path from command line
    const imagePath = process.argv[2];
    
    if (!imagePath) {
      // Write to stderr so it doesn't interfere with JSON output
      process.stderr.write('Usage: node ocr_test_wrapper.mjs <image_path>\n');
      process.exit(1);
    }
    
    if (!fs.existsSync(imagePath)) {
      // Write to stderr so it doesn't interfere with JSON output
      process.stderr.write(`Error: Image file not found: ${imagePath}\n`);
      process.exit(1);
    }
    
    // Read image as base64
    const imageBuffer = fs.readFileSync(imagePath);
    const base64Image = 'data:image/jpeg;base64,' + imageBuffer.toString('base64');
    
    // Process with OCR
    const result = await processIDWithOCR(base64Image);
    
    // Output result as JSON to stdout (Python will capture this)
    // Use console.log for clean JSON output
    console.log(JSON.stringify(result, null, 2));
    
    process.exit(result.success ? 0 : 1);
    
  } catch (error) {
    // Output error as JSON to stdout
    console.log(JSON.stringify({
      success: false,
      error: error.message
    }, null, 2));
    process.exit(1);
  }
}

main();
