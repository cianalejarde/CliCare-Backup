// hashpassword.js
const bcrypt = require('bcryptjs');
require('dotenv').config();

const { createClient } = require('@supabase/supabase-js');

const SUPABASE_URL = process.env.REACT_APP_SUPABASE_URL;
const SUPABASE_ANON_KEY = process.env.REACT_APP_SUPABASE_ANON_KEY;
const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);

const hashPassword = async (password) => {
  const saltRounds = 12;
  return await bcrypt.hash(password, saltRounds);
};

const isPasswordHashed = (password) => {
  return password.startsWith('$2');
};

const updateAdminPassword = async (admin) => {
  if (isPasswordHashed(admin.password)) {
    return { success: true, alreadyHashed: true };
  }

  try {
    const hashedPassword = await hashPassword(admin.password);
    
    const { error } = await supabase
      .from('admin')
      .update({ password: hashedPassword })
      .eq('id', admin.id);

    if (error) {
      return { success: false, error };
    }

    return { success: true, alreadyHashed: false };
  } catch (error) {
    return { success: false, error };
  }
};

const updateStaffPassword = async (staff) => {
  if (isPasswordHashed(staff.password)) {
    return { success: true, alreadyHashed: true };
  }

  try {
    const hashedPassword = await hashPassword(staff.password);
    
    const { error } = await supabase
      .from('staff')
      .update({ password: hashedPassword })
      .eq('id', staff.id);

    if (error) {
      return { success: false, error };
    }

    return { success: true, alreadyHashed: false };
  } catch (error) {
    return { success: false, error };
  }
};

const hashAdminPasswords = async () => {
  const { data: admins, error } = await supabase
    .from('admin')
    .select('id, healthadmin_id, password, name');

  if (error) {
    throw new Error(`Failed to fetch admins: ${error.message}`);
  }

  for (const admin of admins) {
    const result = await updateAdminPassword(admin);
    
    if (!result.success) {
      throw new Error(`Failed to update admin ${admin.healthadmin_id}: ${result.error.message}`);
    }
  }

  return admins.length;
};

const hashStaffPasswords = async () => {
  const { data: staff, error } = await supabase
    .from('staff')
    .select('id, staff_id, password, name');

  if (error) {
    throw new Error(`Failed to fetch staff: ${error.message}`);
  }

  for (const member of staff) {
    const result = await updateStaffPassword(member);
    
    if (!result.success) {
      throw new Error(`Failed to update staff ${member.staff_id}: ${result.error.message}`);
    }
  }

  return staff.length;
};

const hashAllPasswords = async () => {
  try {
    const adminCount = await hashAdminPasswords();
    const staffCount = await hashStaffPasswords();
    
    return {
      success: true,
      adminCount,
      staffCount
    };
  } catch (error) {
    return {
      success: false,
      error: error.message
    };
  }
};

const hashSpecificPasswords = async () => {
  const passwords = [
    'admin123',
    'doctor123',
    'nurse123',
    'staff123'
  ];

  const results = [];

  for (const password of passwords) {
    try {
      const hashed = await hashPassword(password);
      results.push({
        original: password,
        hashed: hashed
      });
    } catch (error) {
      results.push({
        original: password,
        error: error.message
      });
    }
  }

  return results;
};

const showUsage = () => {
  process.stdout.write(`Usage:
  node hash-passwords.js --all      # Hash all passwords in database
  node hash-passwords.js --specific # Hash specific test passwords
`);
};

const main = async () => {
  const args = process.argv.slice(2);
  
  try {
    if (args.includes('--specific')) {
      const results = await hashSpecificPasswords();
      process.stdout.write(JSON.stringify(results, null, 2) + '\n');
    } else if (args.includes('--all')) {
      const result = await hashAllPasswords();
      if (result.success) {
        process.stdout.write(`Password hashing completed. Admins: ${result.adminCount}, Staff: ${result.staffCount}\n`);
      } else {
        process.stderr.write(`Error: ${result.error}\n`);
        process.exit(1);
      }
    } else {
      showUsage();
    }
  } catch (error) {
    process.stderr.write(`Error: ${error.message}\n`);
    process.exit(1);
  }
  
  process.exit(0);
};

main();