using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using FormSerialisation;

namespace Interferometer_ATP_UI
{
    public partial class Form1 : Form
    {

        //private string filePath;
        //constructor runs script that opens mx if it is not
        //opens FormManufacturing.appx
        public Form1()
        {
            InitializeComponent();
            //make sure window not resizable
            this.FormBorderStyle = FormBorderStyle.FixedSingle;
        }


        // loads a python file
        public void runPythonFile(string path)
        {
            Process p = new Process();
            p.StartInfo = new ProcessStartInfo()
            {
                FileName = "C:\\Python312\\python.exe",
                Arguments = path,
                RedirectStandardOutput = true,
                UseShellExecute = false,
                CreateNoWindow = true
            };
            p.Start();

            string output = p.StandardOutput.ReadToEnd();
            Console.WriteLine(output);
            p.WaitForExit();
        }


        // opens save dialog and saves app state to user defined location
        public void saveTest_Click(object sender, EventArgs e)
        {
            var fileContent = string.Empty;
            var filePath = string.Empty;

            using (SaveFileDialog ofd = new SaveFileDialog())
            {
                ofd.InitialDirectory = "C:\\Users\\ESmith\\Documents";
                ofd.Filter = "xml files (*.xml)|*.xml|All files (*.*)|*.*";
                ofd.Title = "Save Test File";
                ofd.RestoreDirectory = true;

                if (ofd.ShowDialog() == DialogResult.OK)
                {
                    filePath = ofd.FileName;



                    // open the file
                    var fileStream = ofd.OpenFile();

                    using (StreamReader sr = new StreamReader(fileStream))
                    {
                        fileContent = sr.ReadToEnd();
                    }
                    //saving the file as xml
                    FormSerialisor.Serialise(this, filePath);

                }
            }

            //MessageBox.Show(fileContent, "File Content Path: " + filePath, MessageBoxButtons.OK);
        }


        public void loadTest_Click(Object sender, EventArgs e)
        {
            var fileContent = string.Empty;
            var filePath = string.Empty;

            using (OpenFileDialog ofd = new OpenFileDialog())
            {
                ofd.InitialDirectory = "C:\\Users\\ESmith\\Documents";
                ofd.Filter = "xml files (*.xml)|*.xml|All files (*.*)|*.*";
                ofd.Title = "Load Test File";
                ofd.RestoreDirectory = true;

                if (ofd.ShowDialog() == DialogResult.OK)
                {
                    filePath = ofd.FileName;

                    var fileStream = ofd.OpenFile();
                    using (StreamReader sr = new StreamReader(fileStream))
                    {
                        fileContent = sr.ReadToEnd();
                    }

                }
            }
            //loading the xml file
            FormSerialisor.Deserialise(this, filePath);
            //MessageBox.Show(fileContent, "File Content Path: " + filePath, MessageBoxButtons.OK);
        }

        private void button1_Click(object sender, EventArgs e)
        {
            runPythonFile("C:\\Repos\\ATP-0633-01-02_Interferomter_Testing\\main.py");
        }

        private void comboBox1_SelectedIndexChanged(object sender, EventArgs e)
        {

        }
    }
}
