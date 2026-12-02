## Put the flower files on your Pico

--- task ---

Connect your Pico to your computer with a USB data cable. Open Thonny and select **MicroPython (Raspberry Pi Pico)** in the bottom-right corner.

If this is your first time using Thonny or MicroPython, follow the [Introduction to Raspberry Pi Pico guide](https://projects.raspberrypi.org/en/projects/introduction-to-the-pico/0).

--- /task ---

--- task ---

Choose **View → Files**. In the upper pane, **This computer**, open the **starter** folder where you saved your downloads. You should see **connection.py**, **index.html**, and **main.py**.

The lower pane shows your **Raspberry Pi Pico**. Keep it at the top level, where you can see the **lib** folder.

![Thonny’s Files pane with the three starter files on the computer above and the Raspberry Pi Pico below.](images/thonny-before-upload.png)

--- /task ---

--- task ---

In **This computer**, click **connection.py**, then hold **Shift** and click **main.py**. All three filenames should be highlighted.

Right-click one of the highlighted files and choose **Upload to /**. On a Mac trackpad, you can use a two-finger click. The slash means the Pico’s top-level folder.

![The menu for main.py in the upper file pane. Upload to / appears just below Show hidden files.](images/thonny-upload-menu.png)

If Thonny asks **Overwrite?**, check the filenames. Choose **OK** if you want to replace those files on the Pico with your prepared starter files.

Thonny shows **Uploading 3 items to /** while it copies the files.

![Thonny’s Uploading window shows the three-file transfer at 84%.](images/thonny-upload-progress.png)

When the upload finishes, check that **connection.py**, **index.html**, and **main.py** appear in the lower **Raspberry Pi Pico** pane.

--- /task ---

### Now run your code

--- task ---

In the **Raspberry Pi Pico** pane, double-click **main.py**. Click the green **Run** button in Thonny. Look for **Your flower starter is ready.** in the Shell.

![The Pico pane lists connection.py, index.html, and main.py. The Shell shows “Your flower starter is ready.”](images/thonny-after-upload.png)

--- /task ---

--- collapse ---
---
title: The Shell says it cannot import a module
---

If the missing module is **connection**, check that **connection.py** appears alongside **main.py** in the Pico pane.

If it is **picozero** or **requests**, select **Tools → Manage packages**, search for the missing package, and install it on the Pico. Run **main.py** again.

--- /collapse ---
