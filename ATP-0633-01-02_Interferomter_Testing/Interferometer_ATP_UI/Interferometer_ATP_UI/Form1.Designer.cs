namespace Interferometer_ATP_UI
{
    partial class Form1
    {
        /// <summary>
        ///  Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        ///  Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }
        #region Windows Form Designer generated code

        /// <summary>
        ///  Required method for Designer support - do not modify
        ///  the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            App = new TabControl();
            tabPage1 = new TabPage();
            comboBox1 = new ComboBox();
            checkBox1 = new CheckBox();
            loadTest1 = new Button();
            saveTest1 = new Button();
            checkBox2 = new CheckBox();
            App.SuspendLayout();
            tabPage1.SuspendLayout();
            SuspendLayout();
            // 
            // App
            // 
            App.Controls.Add(tabPage1);
            App.Location = new Point(12, 12);
            App.Name = "App";
            App.SelectedIndex = 0;
            App.Size = new Size(1160, 577);
            App.TabIndex = 0;
            // 
            // tabPage1
            // 
            tabPage1.Controls.Add(checkBox2);
            tabPage1.Controls.Add(comboBox1);
            tabPage1.Controls.Add(checkBox1);
            tabPage1.Controls.Add(loadTest1);
            tabPage1.Controls.Add(saveTest1);
            tabPage1.Location = new Point(4, 24);
            tabPage1.Name = "tabPage1";
            tabPage1.Padding = new Padding(3);
            tabPage1.Size = new Size(1152, 549);
            tabPage1.TabIndex = 0;
            tabPage1.Text = "Setup";
            tabPage1.UseVisualStyleBackColor = true;
            // 
            // comboBox1
            // 
            comboBox1.FormattingEnabled = true;
            comboBox1.Location = new Point(125, 73);
            comboBox1.Name = "comboBox1";
            comboBox1.Size = new Size(76, 23);
            comboBox1.TabIndex = 3;
            comboBox1.SelectedIndexChanged += comboBox1_SelectedIndexChanged;
            // 
            // checkBox1
            // 
            checkBox1.AutoSize = true;
            checkBox1.Location = new Point(260, 144);
            checkBox1.Name = "checkBox1";
            checkBox1.Size = new Size(83, 19);
            checkBox1.TabIndex = 2;
            checkBox1.Text = "checkBox1";
            checkBox1.UseVisualStyleBackColor = true;
            // 
            // loadTest1
            // 
            loadTest1.Location = new Point(87, 520);
            loadTest1.Name = "loadTest1";
            loadTest1.Size = new Size(75, 23);
            loadTest1.TabIndex = 1;
            loadTest1.Text = "Load Test";
            loadTest1.UseVisualStyleBackColor = true;
            loadTest1.Click += loadTest_Click;
            // 
            // saveTest1
            // 
            saveTest1.Location = new Point(6, 520);
            saveTest1.Name = "saveTest1";
            saveTest1.Size = new Size(75, 23);
            saveTest1.TabIndex = 0;
            saveTest1.Text = "Save Test";
            saveTest1.UseVisualStyleBackColor = true;
            saveTest1.Click += saveTest_Click;
            // 
            // checkBox2
            // 
            checkBox2.AutoSize = true;
            checkBox2.Location = new Point(586, 275);
            checkBox2.Name = "checkBox2";
            checkBox2.Size = new Size(83, 19);
            checkBox2.TabIndex = 4;
            checkBox2.Text = "checkBox2";
            checkBox2.UseVisualStyleBackColor = true;
            // 
            // Form1
            // 
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            ClientSize = new Size(1184, 601);
            Controls.Add(App);
            Name = "Form1";
            Text = "ATP Interferometer testing";
            App.ResumeLayout(false);
            tabPage1.ResumeLayout(false);
            tabPage1.PerformLayout();
            ResumeLayout(false);
        }

        private void Button2_Click(object sender, EventArgs e)
        {
            throw new NotImplementedException();
        }

        #endregion

        private TabControl App;
        private TabPage tabPage1;
        private Button loadTest1;
        private Button saveTest1;
        private CheckBox checkBox1;
        private ComboBox comboBox1;
        private CheckBox checkBox2;
    }
}
