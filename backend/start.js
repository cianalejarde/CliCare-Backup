// start.js
const { spawn } = require('child_process');
const fs = require('fs');
require('dotenv').config();

const checkRequiredFiles = () => {
  const required = ['server.js', 'package.json', '.env'];
  const missing = required.filter(f => !fs.existsSync(f));
  
  if (missing.length) {
    process.stderr.write('Missing required files: ' + missing.join(', ') + '\n');
    process.exit(1);
  }
};

const checkEnvironment = () => {
  const required = ['REACT_APP_SUPABASE_URL', 'REACT_APP_SUPABASE_ANON_KEY', 'JWT_SECRET'];
  const missing = required.filter(v => !process.env[v]);
  
  if (missing.length) {
    process.stderr.write('Missing environment variables: ' + missing.join(', ') + '\n');
    return false;
  }
  
  return true;
};

const installDependencies = () => {
  return new Promise((resolve, reject) => {
    const install = spawn('npm', ['install'], { stdio: 'inherit', shell: true });
    install.on('close', code => {
      if (code !== 0) {
        reject(new Error('Failed to install dependencies'));
      } else {
        resolve();
      }
    });
  });
};

const checkDependencies = async () => {
  if (!fs.existsSync('node_modules')) {
    await installDependencies();
  }
};

const initializeDatabase = () => {
  return new Promise((resolve, reject) => {
    const init = spawn('node', ['initializeAdminDatabase.js'], { stdio: 'pipe', shell: true });
    let output = '';
    
    init.stdout.on('data', data => output += data.toString());
    init.stderr.on('data', data => output += data.toString());
    
    init.on('close', code => {
      if (code === 0) {
        resolve();
      } else {
        process.stderr.write('Database initialization failed\n');
        process.stderr.write(output);
        reject(new Error('Database initialization failed'));
      }
    });
  });
};

const startServer = () => {
  if (!checkEnvironment()) {
    process.exit(1);
  }

  const server = spawn('node', ['server.js'], { stdio: 'inherit', shell: true });
  
  server.on('close', code => {
    process.exit(code);
  });
  
  server.on('error', error => {
    process.stderr.write(`Failed to start server: ${error.message}\n`);
    process.exit(1);
  });

  const handleShutdown = () => {
    server.kill('SIGINT');
  };

  process.on('SIGINT', handleShutdown);
  process.on('SIGTERM', handleShutdown);
};

const showHelp = () => {
  process.stdout.write(`CliCare Admin Backend Startup Script
=====================================
Usage: node start.js [options]

Options:
  --help, -h     Show this help message
  --init-db      Initialize database only
  --check-env    Check environment configuration only

Examples:
  node start.js              # Start the backend server
  node start.js --init-db    # Initialize database only
  node start.js --check-env  # Check environment only
`);
};

const main = async () => {
  try {
    checkRequiredFiles();
    
    if (fs.existsSync('initializeAdminDatabase.js')) {
      await initializeDatabase();
    }
    
    await checkDependencies();
    startServer();
  } catch (error) {
    process.stderr.write(`Startup failed: ${error.message}\n`);
    process.exit(1);
  }
};

const handleArguments = () => {
  const args = process.argv.slice(2);
  
  if (args.includes('--help') || args.includes('-h')) {
    showHelp();
    process.exit(0);
  }
  
  if (args.includes('--init-db')) {
    initializeDatabase()
      .then(() => process.exit(0))
      .catch(() => process.exit(1));
    return;
  }
  
  if (args.includes('--check-env')) {
    process.exit(checkEnvironment() ? 0 : 1);
    return;
  }
  
  main();
};

handleArguments();