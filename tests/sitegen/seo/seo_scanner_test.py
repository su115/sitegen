from unittest import TestCase
from unittest.mock import patch, Mock, MagicMock
from sitegen.seo.seo_scanner import PageScanner, make_scan

PATH = 'sitegen.seo.seo_scanner'

class MakeScanTest(TestCase):
    @patch(PATH+'.sys.exit',autospec=True)
    @patch(PATH+'.PageScanner',autospec=True)
    @patch(PATH+'.load_rules',autospec=True)
    @patch(PATH+'.Config',autospec=True)
    def test_make_scan(self, mock_sc,mock_load,mock_ps, mock_e):
        mock_ps.return_value.results = []        

        make_scan('verbose')

        mock_sc.assert_called_once()
        mock_sc.return_value.load_config.assert_called_once()
        mock_load.assert_called_once()
        mock_ps.assert_called_once_with(sconfig=mock_sc.return_value.load_config.return_value,rules=mock_load.return_value)

        mock_ps.return_value.verify.assert_called_once()
        mock_ps.return_value.show.assert_called_once_with(verbose='verbose')
        mock_e.assert_called_once_with(0)



    @patch(PATH+'.sys.exit',autospec=True)
    @patch(PATH+'.PageScanner',autospec=True)
    @patch(PATH+'.load_rules',autospec=True)
    @patch(PATH+'.Config',autospec=True)
    def test_make_scan_err_found(self, mock_sc,mock_load,mock_ps, mock_e):
        mock_ps.return_value.results = ['TITILE-01']        

        make_scan('verbose')

        mock_sc.assert_called_once()
        mock_sc.return_value.load_config.assert_called_once()
        mock_load.assert_called_once()
        mock_ps.assert_called_once_with(sconfig=mock_sc.return_value.load_config.return_value,rules=mock_load.return_value)

        mock_ps.return_value.verify.assert_called_once()
        mock_ps.return_value.show.assert_called_once_with(verbose='verbose')
        mock_e.assert_called_once_with(1)



class PageScannerTest(TestCase):
    @patch(PATH+'.PageContext',autospec=True)
    def test_verify(self, mock_pc):
        rule = Mock()
        rule.verify.return_value = ['out']
        rules = [rule]
        pcon = mock_pc.return_value.setup.return_value
        f1 = Mock()
        f1.is_file.return_value = False
        f2 = Mock()
        f2.is_file.return_value = True
        f3 = MagicMock()
        f3.__str__.return_value = 'f3'
        f3.is_file.return_value = True
        root_dir = Mock()
        root_dir.rglob.return_value = [f1,f2, f3]
        sconfig = Mock(sites_directory=root_dir, seo_scanner_exclude=['f3'])
        page_scanner =  PageScanner(sconfig=sconfig,rules=[rule])

        page_scanner.verify()

        rule.verify.assert_called_once_with(pcon)
        root_dir.rglob.assert_called_once_with("*.html")
        mock_pc.return_value.setup.assert_called_once_with(file_path=f2,site_config=sconfig)
        self.assertEqual(['out'],page_scanner.results)


    def test_show(self):
        r = Mock()
        page_scanner =  PageScanner('sconfig','rules')
        page_scanner.results = [r]
        
        page_scanner.show(False)

        r.show_short.assert_called_once()
        r.show_verbose.assert_not_called()

    def test_show_verbose(self):
        r = Mock()
        page_scanner =  PageScanner('sconfig','rules')
        page_scanner.results = [r]
        
        page_scanner.show(True)

        r.show_short.assert_called_once()
        r.show_verbose.assert_called_once()


