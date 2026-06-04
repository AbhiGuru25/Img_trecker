const { app, BrowserWindow, shell } = require('electron');
const path = require('path');

// Start the daemon in the background
require('./index.js');

function createWindow () {
  const mainWindow = new BrowserWindow({
    width: 450,
    height: 550,
    title: "WhatsApp Sync Daemon",
    autoHideMenuBar: true,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  mainWindow.loadFile('ui.html');
  
  // Prevent links from opening in the Electron app
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
}

// Single instance lock
const gotTheLock = app.requestSingleInstanceLock();

if (!gotTheLock) {
  app.quit();
} else {
  app.on('second-instance', (event, commandLine, workingDirectory) => {
    // Someone tried to run a second instance, we should focus our window.
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    createWindow();
  });

  app.on('window-all-closed', function () {
    // Keep running in background on macOS, but quit on Windows
    if (process.platform !== 'darwin') app.quit();
  });
}
