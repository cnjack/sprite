/**
 * PM2 Ecosystem Configuration
 * For test environment deployment
 *
 * Usage:
 *   pm2 start ecosystem.config.js    # Start all services
 *   pm2 stop ecosystem.config.js     # Stop all services
 *   pm2 restart ecosystem.config.js  # Restart all services
 *   pm2 delete ecosystem.config.js   # Delete all processes
 *   pm2 logs                         # View logs
 *   pm2 monit                        # Monitor resources
 */

module.exports = {
  apps: [
    {
      name: 'sprite-backend',
      cwd: './backend',
      script: 'uv',
      args: 'run uvicorn sprite.main:app --host 0.0.0.0 --port 8000',
      interpreter: 'none',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {},
      error_file: './logs/backend-error.log',
      out_file: './logs/backend-out.log',
      log_file: './logs/backend-combined.log',
      time: true,
      merge_logs: true,
    },
    {
      name: 'sprite-frontend',
      cwd: './frontend',
      script: 'node',
      args: 'server.js',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '200M',
      env: {},
      error_file: './logs/frontend-error.log',
      out_file: './logs/frontend-out.log',
      log_file: './logs/frontend-combined.log',
      time: true,
      merge_logs: true,
    },
  ],
};
