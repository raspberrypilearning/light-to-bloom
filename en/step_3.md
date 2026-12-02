## Put the flower files on your Pico

--- task ---

Choose **View → Files**. Under **This computer**, open **light-to-bloom**. Click **connection.py**, then hold **Shift** and click **main.py** to select all three files.

![In the light-to-bloom folder, connection.py, index.html and main.py are selected.](images/thonny-before-upload.png)

--- /task ---

--- task ---

Right-click one of the selected files and choose **Upload to /**.

![Thonny’s menu with Upload to / highlighted beside the three selected files in light-to-bloom.](images/thonny-upload-menu.png)

If you’re replacing earlier copies, choose **OK** when Thonny asks. Wait for the upload box to close.

![Thonny uploading three files to the Pico.](images/thonny-upload-progress.png)

--- /task ---

### Now run your code

--- task ---

Under **Raspberry Pi Pico**, double-click **main.py**. Click the green **Run** button. Look for **Your flower starter is ready.**

![The Pico file list and the starter message in the Shell.](images/thonny-after-upload.png)

--- /task ---

--- collapse ---
---
title: The Shell says ImportError
---

Missing **connection**? Check that **connection.py** is on the Pico. Missing **picozero** or **requests**? Install it using **Tools → Manage packages**, then run **main.py** again.

--- /collapse ---
