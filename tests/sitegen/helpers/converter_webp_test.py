from unittest import TestCase
from unittest.mock import patch, Mock, call, MagicMock
from sitegen.helpers.converter_webp import convert_directory, convert_image

PATH = 'sitegen.helpers.converter_webp'

def create_file(suffix):
    f = Mock(suffix=suffix)
    f.is_file.return_value = True
    return f
    
class ConvertDirectoryTest(TestCase):

    def test_is_not_dir(self):
        directory = Mock()
        directory.is_dir.return_value = False

        with self.assertRaises(ValueError):
            convert_directory(directory)

    @patch(PATH+'.convert_image',autospec=True)
    def test_files(self, mock_ci):
        files = [
    create_file('.webp'),
    create_file('.jpg'),
    create_file('.jpeg'),
    create_file('.png'),
]
        quality = 89
        output_dir = Mock()
        
        convert_calls = [
    call(files[1],output_dir, quality),
    call(files[2],output_dir, quality),
    call(files[3],output_dir, quality),

] 
        directory = MagicMock()
        directory.is_dir.return_value=True
        directory.iterdir.return_value = files
        directory.__truediv__.return_value = output_dir

        convert_directory(directory,quality)

        output_dir.mkdir.assert_called_once_with(exist_ok=True)
        mock_ci.assert_has_calls(convert_calls)




class ConvertImageTest(TestCase):
    def setUp(self):
        self.output_file = Mock()
        self.output_file.stat.return_value = Mock(st_size=100) 

        self.output_dir = MagicMock()
        self.output_dir.__truediv__.return_value = self.output_file

        self.file = Mock()
        self.file.name = 'some_name'
        self.file.stem = 'stem'
        self.file.stat.return_value = Mock(st_size=400)


    @patch(PATH+'.Image.open',autospec=True)
    def test_rgb(self, mock_open):
        image = Mock()
        image.mode = 'RGB'
        mock_open.return_value.__enter__.return_value = image

        convert_image(self.file, self.output_dir)

        self.output_dir.__truediv__.assert_called_once_with('stem.webp')
        image.save.assert_called_once_with(self.output_file,'WEBP',quality=85,method=6)
        mock_open.assert_called_once_with(self.file)



    @patch(PATH+'.Image.open',autospec=True)
    def test_rgba(self, mock_open):
        image = Mock()
        image.mode = 'RGBA'
        mock_open.return_value.__enter__.return_value = image

        convert_image(self.file, self.output_dir)

        self.output_dir.__truediv__.assert_called_once_with('stem.webp')
        image.save.assert_called_once_with(self.output_file,'WEBP',quality=85,method=6)
        mock_open.assert_called_once_with(self.file)


    @patch(PATH+'.Image.open',autospec=True)
    def test_mode_not_set_rgb(self, mock_open):
        c_image = Mock()
        

        image = Mock()
        image.info = []
        image.convert.return_value = c_image
        image.mode = '???'
        mock_open.return_value.__enter__.return_value = image

        convert_image(self.file, self.output_dir)

        self.output_dir.__truediv__.assert_called_once_with('stem.webp')
        c_image.save.assert_called_once_with(self.output_file,'WEBP',quality=85,method=6)
        mock_open.assert_called_once_with(self.file)

        image.convert.assert_called_once_with('RGB')



    @patch(PATH+'.Image.open',autospec=True)
    def test_mode_not_set_rgba(self, mock_open):
        c_image = Mock()
        

        image = Mock()
        image.info = ['transparency']
        image.convert.return_value = c_image
        image.mode = '???'
        mock_open.return_value.__enter__.return_value = image

        convert_image(self.file, self.output_dir)

        self.output_dir.__truediv__.assert_called_once_with('stem.webp')
        c_image.save.assert_called_once_with(self.output_file,'WEBP',quality=85,method=6)
        mock_open.assert_called_once_with(self.file)

        image.convert.assert_called_once_with('RGBA')
